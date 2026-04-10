import chromadb
import sqlite3
import json
import os
from datetime import datetime
from typing import List, Optional

class DonnaMemory:
    """Hybrid memory: ChromaDB for semantic search, SQLite for structured data"""
    
    def __init__(self, memory_path: str):
        self.memory_path = memory_path
        os.makedirs(memory_path, exist_ok=True)
        
        # Vector memory
        self.chroma_client = chromadb.PersistentClient(path=f"{memory_path}/chroma")
        self.collection = self.chroma_client.get_or_create_collection("conversations")
        
        # Structured memory
        self.db_path = f"{memory_path}/donna.db"
        self._init_db()
        
    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('''
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                user_input TEXT,
                donna_response TEXT
            )
        ''')
        c.execute('''
            CREATE TABLE IF NOT EXISTS preferences (
                key TEXT PRIMARY KEY,
                value TEXT,
                updated_at TEXT
            )
        ''')
        conn.commit()
        conn.close()
        
    def add_conversation(self, user_input: str, donna_response: str):
        """Store conversation in both vector and SQL"""
        timestamp = datetime.now().isoformat()
        combined = f"User: {user_input}\nDonna: {donna_response}"
        
        # ChromaDB
        self.collection.add(
            documents=[combined],
            metadatas=[{"timestamp": timestamp, "type": "conversation"}],
            ids=[f"conv_{timestamp}"]
        )
        
        # SQLite
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute(
            "INSERT INTO conversations (timestamp, user_input, donna_response) VALUES (?, ?, ?)",
            (timestamp, user_input, donna_response)
        )
        conn.commit()
        conn.close()
        
    def recall_relevant(self, query: str, n_results: int = 3) -> List[str]:
        """Semantic search through memories"""
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results
            )
            return results['documents'][0] if results['documents'] else []
        except Exception as e:
            print(f"Memory search error: {e}")
            return []
            
    def store_preference(self, key: str, value: str):
        """Store user preference"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute(
            "INSERT OR REPLACE INTO preferences (key, value, updated_at) VALUES (?, ?, ?)",
            (key, value, datetime.now().isoformat())
        )
        conn.commit()
        conn.close()
        
    def get_preference(self, key: str) -> Optional[str]:
        """Retrieve preference"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("SELECT value FROM preferences WHERE key = ?", (key,))
        result = c.fetchone()
        conn.close()
        return result[0] if result else None
        
    def get_recent_context(self, limit: int = 5) -> str:
        """Get recent conversation history"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute(
            "SELECT user_input, donna_response FROM conversations ORDER BY timestamp DESC LIMIT ?",
            (limit,)
        )
        results = c.fetchall()
        conn.close()
        
        if not results:
            return ""
            
        context = []
        for user, donna in reversed(results):
            context.append(f"User: {user}\nDonna: {donna}")
        return "\n".join(context)
