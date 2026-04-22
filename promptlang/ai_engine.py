"""
PromptLang AI Engine
Connects to local or cloud AI models with minimal RAM usage.
Supports Ollama (local) and OpenAI-compatible APIs.
"""

import os
import json
import requests
from typing import Optional, Generator


class AIEngine:
    """
    AI Engine for PromptLang.
    Designed for low-RAM systems (2GB).
    Supports streaming responses to minimize memory usage.
    """
    
    def __init__(self, model: str = None, api_base: str = None, api_key: str = None):
        """
        Initialize the AI engine.
        
        Args:
            model: Model name (e.g., 'phi3', 'llama3.2', 'gpt-3.5-turbo')
            api_base: API base URL (for local: 'http://localhost:11434')
            api_key: API key (for cloud services)
        """
        # Auto-detect configuration from environment
        self.model = model or os.getenv('AI_MODEL', 'phi3')
        self.api_base = api_base or os.getenv('AI_API_BASE', 'http://localhost:11434')
        self.api_key = api_key or os.getenv('OPENAI_API_KEY', '')
        
        # Determine mode: 'local' (Ollama) or 'cloud' (OpenAI-compatible)
        if self.api_key:
            self.mode = 'cloud'
            # Default to OpenAI base if not specified
            if not api_base:
                self.api_base = os.getenv('AI_API_BASE', 'https://api.openai.com/v1')
        else:
            self.mode = 'local'
        
        # Context for maintaining conversation history
        self.context_messages = []
        self.max_context_length = 5  # Keep only last 5 exchanges for low RAM
        
    def _build_prompt(self, user_prompt: str, context: str = None) -> dict:
        """Build the prompt payload for the AI."""
        system_message = "You are a helpful programming assistant. You write clean, working code and explain concepts clearly. Keep responses concise."
        
        if context:
            system_message += f"\nCurrent context: {context}"
        
        if self.mode == 'local':
            # Ollama format
            return {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_message},
                    *self.context_messages,
                    {"role": "user", "content": user_prompt}
                ],
                "stream": True,
                "options": {
                    "temperature": 0.7,
                    "num_predict": 2048
                }
            }
        else:
            # OpenAI-compatible format
            return {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_message},
                    *self.context_messages,
                    {"role": "user", "content": user_prompt}
                ],
                "stream": True,
                "temperature": 0.7,
                "max_tokens": 2048
            }
    
    def _update_context(self, user_prompt: str, assistant_response: str):
        """Update conversation context (limited for low RAM)."""
        self.context_messages.append({"role": "user", "content": user_prompt})
        self.context_messages.append({"role": "assistant", "content": assistant_response})
        
        # Trim context to prevent memory buildup
        while len(self.context_messages) > self.max_context_length * 2:
            self.context_messages.pop(0)
            self.context_messages.pop(0)
    
    def clear_context(self):
        """Clear conversation context."""
        self.context_messages = []
    
    def query(self, prompt: str, context: str = None) -> Generator[str, None, None]:
        """
        Send a prompt to the AI and stream the response.
        
        Args:
            prompt: The user's natural language prompt
            context: Optional context string
            
        Yields:
            Chunks of the AI response as they arrive
        """
        payload = self._build_prompt(prompt, context)
        
        headers = {}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
            headers["Content-Type"] = "application/json"
        
        try:
            response = requests.post(
                f"{self.api_base}/chat/completions",
                json=payload,
                headers=headers,
                stream=True,
                timeout=120
            )
            response.raise_for_status()
            
            full_response = ""
            
            # Process streaming response line by line (low memory)
            for line in response.iter_lines():
                if line:
                    line_str = line.decode('utf-8')
                    
                    if self.mode == 'local':
                        # Ollama streaming format
                        try:
                            data = json.loads(line_str)
                            if 'message' in data and 'content' in data['message']:
                                chunk = data['message']['content']
                                full_response += chunk
                                yield chunk
                        except json.JSONDecodeError:
                            continue
                    else:
                        # OpenAI streaming format (SSE)
                        if line_str.startswith('data: '):
                            data_str = line_str[6:]
                            if data_str.strip() == '[DONE]':
                                break
                            try:
                                data = json.loads(data_str)
                                if 'choices' in data and len(data['choices']) > 0:
                                    delta = data['choices'][0].get('delta', {})
                                    chunk = delta.get('content', '')
                                    if chunk:
                                        full_response += chunk
                                        yield chunk
                            except json.JSONDecodeError:
                                continue
            
            # Update context after complete response
            self._update_context(prompt, full_response)
            
        except requests.exceptions.ConnectionError:
            yield "\n[Error] Cannot connect to AI service.\n"
            if self.mode == 'local':
                yield "[Hint] Is Ollama running? Try: ollama serve\n"
            else:
                yield "[Hint] Check your API key and network connection.\n"
        except requests.exceptions.Timeout:
            yield "\n[Error] Request timed out. The model may be busy.\n"
        except Exception as e:
            yield f"\n[Error] {str(e)}\n"
    
    def query_sync(self, prompt: str, context: str = None) -> str:
        """
        Send a prompt and get the complete response as a string.
        
        Args:
            prompt: The user's natural language prompt
            context: Optional context string
            
        Returns:
            Complete AI response as a string
        """
        return ''.join(self.query(prompt, context))
    
    def is_available(self) -> bool:
        """Check if the AI service is available."""
        try:
            if self.mode == 'local':
                response = requests.get(f"{self.api_base}/api/tags", timeout=5)
                return response.status_code == 200
            else:
                # Simple health check for cloud
                response = requests.get(
                    f"{self.api_base}/models",
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    timeout=5
                )
                return response.status_code in [200, 401]  # 401 means auth works
        except:
            return False
    
    def list_models(self) -> list:
        """List available models."""
        try:
            if self.mode == 'local':
                response = requests.get(f"{self.api_base}/api/tags", timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    return [model['name'] for model in data.get('models', [])]
            else:
                response = requests.get(
                    f"{self.api_base}/models",
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    timeout=5
                )
                if response.status_code == 200:
                    data = response.json()
                    return [model['id'] for model in data.get('data', [])]
        except:
            pass
        return []


def create_engine(model: str = None, api_base: str = None, api_key: str = None) -> AIEngine:
    """Factory function to create an AI engine instance."""
    return AIEngine(model=model, api_base=api_base, api_key=api_key)


if __name__ == "__main__":
    # Test the AI engine
    print("Testing AI Engine...")
    engine = create_engine()
    
    print(f"Mode: {engine.mode}")
    print(f"Model: {engine.model}")
    print(f"Available: {engine.is_available()}")
    
    if engine.is_available():
        print("\nAvailable models:", engine.list_models())
        print("\nTest query: 'Say hello in one sentence'")
        response = engine.query_sync("Say hello in one sentence")
        print(f"Response: {response}")
    else:
        print("\nAI service not available.")
        print("For local AI, install Ollama: https://ollama.ai")
        print("Then run: ollama pull phi3")
