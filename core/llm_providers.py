"""
LLM provider integrations for OpenAI, Anthropic, and Google Gemini.
"""
import os
import json
import time
from typing import Dict, Any, Optional, List
from abc import ABC, abstractmethod
from django.conf import settings


class LLMProvider(ABC):
    """Base class for LLM providers."""
    
    def __init__(self, api_key: str, model: Optional[str] = None):
        self.api_key = api_key
        self.model = model
    
    @abstractmethod
    def generate(self, messages: List[Dict[str, str]], temperature: float = 0.7, 
                 max_tokens: int = 4000) -> Dict[str, Any]:
        """Generate a response from the LLM."""
        pass
    
    def format_system_message(self, content: str) -> Dict[str, str]:
        """Format a system message."""
        return {"role": "system", "content": content}
    
    def format_user_message(self, content: str) -> Dict[str, str]:
        """Format a user message."""
        return {"role": "user", "content": content}
    
    def format_assistant_message(self, content: str) -> Dict[str, str]:
        """Format an assistant message."""
        return {"role": "assistant", "content": content}


class OpenAIProvider(LLMProvider):
    """OpenAI API provider."""
    
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        api_key = api_key or settings.LLM_PROVIDERS['openai']['api_key']
        model = model or settings.LLM_PROVIDERS['openai']['default_model']
        super().__init__(api_key, model)
    
    def generate(self, messages: List[Dict[str, str]], temperature: float = 0.7,
                 max_tokens: int = 4000) -> Dict[str, Any]:
        """Generate a response using OpenAI API."""
        try:
            import openai
            openai.api_key = self.api_key
            
            start_time = time.time()
            response = openai.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            elapsed_time = time.time() - start_time
            
            return {
                'success': True,
                'content': response.choices[0].message.content,
                'model': self.model,
                'tokens_used': response.usage.total_tokens,
                'response_time': elapsed_time,
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'model': self.model,
            }


class AnthropicProvider(LLMProvider):
    """Anthropic Claude API provider."""
    
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        api_key = api_key or settings.LLM_PROVIDERS['anthropic']['api_key']
        model = model or settings.LLM_PROVIDERS['anthropic']['default_model']
        super().__init__(api_key, model)
    
    def generate(self, messages: List[Dict[str, str]], temperature: float = 0.7,
                 max_tokens: int = 4000) -> Dict[str, Any]:
        """Generate a response using Anthropic API."""
        try:
            import anthropic
            
            client = anthropic.Anthropic(api_key=self.api_key)
            
            # Extract system message if present
            system_message = None
            formatted_messages = []
            for msg in messages:
                if msg['role'] == 'system':
                    system_message = msg['content']
                else:
                    formatted_messages.append(msg)
            
            start_time = time.time()
            response = client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_message if system_message else "",
                messages=formatted_messages
            )
            elapsed_time = time.time() - start_time
            
            return {
                'success': True,
                'content': response.content[0].text,
                'model': self.model,
                'tokens_used': response.usage.input_tokens + response.usage.output_tokens,
                'response_time': elapsed_time,
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'model': self.model,
            }


class GeminiProvider(LLMProvider):
    """Google Gemini API provider."""
    
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        api_key = api_key or settings.LLM_PROVIDERS['gemini']['api_key']
        model = model or settings.LLM_PROVIDERS['gemini']['default_model']
        super().__init__(api_key, model)
    
    def generate(self, messages: List[Dict[str, str]], temperature: float = 0.7,
                 max_tokens: int = 4000) -> Dict[str, Any]:
        """Generate a response using Google Gemini API."""
        try:
            import google.generativeai as genai
            
            genai.configure(api_key=self.api_key)
            model = genai.GenerativeModel(self.model)
            
            # Convert messages to Gemini format
            formatted_messages = []
            for msg in messages:
                role = 'user' if msg['role'] in ['user', 'system'] else 'model'
                formatted_messages.append({
                    'role': role,
                    'parts': [msg['content']]
                })
            
            start_time = time.time()
            response = model.generate_content(
                formatted_messages,
                generation_config={
                    'temperature': temperature,
                    'max_output_tokens': max_tokens,
                }
            )
            elapsed_time = time.time() - start_time
            
            return {
                'success': True,
                'content': response.text,
                'model': self.model,
                'response_time': elapsed_time,
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'model': self.model,
            }


def get_provider(provider_name: str, model: Optional[str] = None) -> LLMProvider:
    """Factory function to get the appropriate LLM provider."""
    providers = {
        'openai': OpenAIProvider,
        'anthropic': AnthropicProvider,
        'gemini': GeminiProvider,
    }
    
    provider_class = providers.get(provider_name.lower())
    if not provider_class:
        raise ValueError(f"Unknown provider: {provider_name}")
    
    return provider_class(model=model)
