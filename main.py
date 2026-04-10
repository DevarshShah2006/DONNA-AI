#!/usr/bin/env python3
import sys
from pathlib import Path

# Ensure imports work
sys.path.insert(0, str(Path(__file__).parent))

from config import config
from core.personality import DonnaPersonality
from core.voice_engine import VoiceEngine
from core.memory import DonnaMemory
from core.system_control import SystemController
from core.llm_engine import LLMEngine
from gui.main_interface import DonnaHUD

class DonnaAssistant:
    """Main assistant controller"""
    
    def __init__(self):
        print("Initializing DONNA...")
        self.config = config
        self.personality = DonnaPersonality(self.config.USER_NAME, self.config.ASSISTANT_NAME)
        self.memory = DonnaMemory(str(self.config.MEMORY_PATH))
        self.system = SystemController()
        self.llm = LLMEngine(self.config)
        
        # Initialize voice with callback
        self.voice = VoiceEngine(self.config, state_callback=self.update_state)
        self.ui = None
        
        print(f"{self.config.ASSISTANT_NAME} is ready for {self.config.USER_NAME}.")
        
    def update_state(self, state: str):
        """Propagate state to UI"""
        if self.ui:
            self.ui.set_state(state)
            
    def process_input(self, text: str) -> str:
        """Process user input"""
        # Check system commands first
        cmd = self.system.parse_command(text)
        if cmd:
            result = self.system.execute(cmd)
            response = self.personality.format_response(result, task_completed=True)
        else:
            # Get memory context
            memories = self.memory.recall_relevant(text)
            memory_str = "\n".join(memories) if memories else ""
            
            # Generate response
            response = self.llm.generate(
                system_prompt=self.personality.get_system_prompt(memory_str),
                user_input=text,
                user_name=self.config.USER_NAME
            )
            
        # Store conversation
        self.memory.add_conversation(text, response)
        return response
        
    def run(self):
        """Start the application"""
        self.ui = DonnaHUD(self)
        self.ui.mainloop()

if __name__ == "__main__":
    assistant = DonnaAssistant()
    assistant.run()
