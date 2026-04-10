import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

@dataclass
class Config:
    # Identity
    USER_NAME: str = os.getenv("USER_NAME", "Harvey")
    ASSISTANT_NAME: str = os.getenv("ASSISTANT_NAME", "Donna")
    
    # API Keys
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    ELEVENLABS_API_KEY: str = os.getenv("ELEVENLABS_API_KEY", "")
    
    # Paths
    BASE_DIR: Path = Path(__file__).parent
    MEMORY_PATH: Path = BASE_DIR / "memory"
    ASSETS_PATH: Path = BASE_DIR / "assets"
    
    # Voice Settings
    WAKE_WORD: str = "hey donna"
    VOICE_ID: str = "21m00Tcm4TlvDq8ikWAM"
    
    @property
    def USE_ELEVENLABS(self) -> bool:
        return bool(self.ELEVENLABS_API_KEY and self.ELEVENLABS_API_KEY.strip())
    
    # LLM Settings
    MODEL_NAME: str = "gpt-4"
    TEMPERATURE: float = 0.7
    MAX_TOKENS: int = 150
    
    # System
    MEMORY_ENABLED: bool = True
    VOICE_RESPONSE: bool = True
    
    def __post_init__(self):
        self.MEMORY_PATH.mkdir(exist_ok=True)
        self.ASSETS_PATH.mkdir(exist_ok=True)

config = Config()
