import openai
from typing import List, Dict

class LLMEngine:
    def __init__(self, config):
        self.config = config
        openai.api_key = config.OPENAI_API_KEY
        
    def generate(self, system_prompt: str, user_input: str, user_name: str) -> str:
        """Generate Donna's response"""
        try:
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_input}
            ]
            
            response = openai.ChatCompletion.create(
                model=self.config.MODEL_NAME,
                messages=messages,
                temperature=self.config.TEMPERATURE,
                max_tokens=self.config.MAX_TOKENS
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"I'm experiencing technical difficulties, {user_name}. {str(e)}"
