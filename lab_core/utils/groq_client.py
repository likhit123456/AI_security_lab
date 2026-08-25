"""
AI Security Lab - Groq Client
============================
Shared Groq API client with logging and safety controls.
"""

from groq import Groq
from config import Config
from typing import Optional, List, Dict
import json

class GroqLabClient:
    """Secure wrapper for Groq API interactions."""

    def __init__(self, model: Optional[str] = None):
        Config.validate()
        self.client = Groq(api_key=Config.GROQ_API_KEY)
        self.model = model or Config.GROQ_MODEL
        self.conversation_history: List[Dict] = []

    def chat(
        self, 
        message: str, 
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        preserve_history: bool = False
    ) -> str:
        """
        Send a chat completion request to Groq.

        Args:
            message: User message
            system_prompt: Optional system prompt
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            preserve_history: Whether to maintain conversation context

        Returns:
            Model response text
        """
        messages = []

        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        if preserve_history and self.conversation_history:
            messages.extend(self.conversation_history)

        messages.append({"role": "user", "content": message})

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature or Config.TEMPERATURE,
                max_tokens=max_tokens or Config.MAX_TOKENS
            )

            result = response.choices[0].message.content

            if preserve_history:
                self.conversation_history.append({"role": "user", "content": message})
                self.conversation_history.append({"role": "assistant", "content": result})

            return result

        except Exception as e:
            return f"[ERROR] API call failed: {str(e)}"

    def reset_history(self):
        """Clear conversation history."""
        self.conversation_history = []

    def get_token_estimate(self, text: str) -> int:
        """Rough token estimation (1 token ≈ 4 chars for English)."""
        return len(text) // 4
