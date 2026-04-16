"""llama.cpp client for AI inference"""
import requests
from typing import List, Dict, Optional


class LlamaCppClient:
    """Client for llama.cpp server (OpenAI-compatible API)"""
    
    def __init__(
        self,
        host: str = '127.0.0.1',
        port: int = 8080,
        timeout: int = 30
    ):
        """
        Initialize llama.cpp client
        
        Args:
            host: Server host (default: 127.0.0.1)
            port: Server port (default: 8080)
            timeout: Request timeout in seconds
        """
        self.base_url = f"http://{host}:{port}"
        self.timeout = timeout
    
    def is_available(self) -> bool:
        """Check if llama.cpp server is available"""
        try:
            response = requests.get(
                f"{self.base_url}/health",
                timeout=2
            )
            return response.status_code == 200
        except:
            return False
    
    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 512
    ) -> Optional[str]:
        """
        Send chat request to llama.cpp
        
        Args:
            messages: List of messages [{"role": "user", "content": "..."}]
            temperature: Sampling temperature (0.0-2.0)
            max_tokens: Maximum tokens to generate
        
        Returns:
            Generated text or None on error
        """
        try:
            response = requests.post(
                f"{self.base_url}/v1/chat/completions",
                json={
                    "messages": messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens
                },
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                return data['choices'][0]['message']['content']
            
            return None
            
        except requests.exceptions.Timeout:
            print("llama.cpp request timeout")
            return None
        except Exception as e:
            print(f"llama.cpp error: {e}")
            return None
    
    def get_models(self) -> List[str]:
        """Get list of loaded models"""
        try:
            response = requests.get(
                f"{self.base_url}/v1/models",
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                return [model['id'] for model in data.get('data', [])]
            
            return []
            
        except Exception as e:
            print(f"Error getting models: {e}")
            return []
