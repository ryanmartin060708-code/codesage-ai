import requests
import json
import logging
from typing import List, Dict, Any, Optional
from app.core.config import settings

logger = logging.getLogger(__name__)

class OllamaClient:
    def __init__(self):
        self.base_url = settings.OLLAMA_HOST.rstrip("/")
        self.model = settings.OLLAMA_MODEL
        self.embedding_model = settings.OLLAMA_EMBEDDING_MODEL
        self._ensure_models_loaded()

    def _ensure_models_loaded(self):
        """
        Queries Ollama base models. If model/embedding model are missing,
        triggers asynchronous model download to avoid crashing.
        """
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code != 200:
                logger.warning("Could not contact Ollama to verify models.")
                return
            
            models = [m.get("name") for m in response.json().get("models", [])]
            
            # Helper to pull missing models
            self._check_and_pull(self.model, models)
            self._check_and_pull(self.embedding_model, models)
            
        except Exception as e:
            logger.warning(f"Failed to check/pull models from Ollama: {str(e)}")

    def _check_and_pull(self, model_name: str, existing_models: List[str]):
        # Match exact name or with tag (e.g. model:latest)
        if model_name in existing_models or f"{model_name}:latest" in existing_models:
            return
        
        logger.info(f"Ollama model '{model_name}' not found. Pulling model...")
        try:
            # Non-blocking request to trigger model pull
            requests.post(f"{self.base_url}/api/pull", json={"name": model_name}, timeout=2)
        except requests.exceptions.ReadTimeout:
            # We expect it to time out if it takes time to download, this is normal for non-blocking
            pass
        except Exception as e:
            logger.error(f"Error triggering pull for '{model_name}': {str(e)}")

    def generate(self, prompt: str, system: Optional[str] = None, json_format: bool = False) -> str:
        """
        Queries Ollama model completion.
        """
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }
        if system:
            payload["system"] = system
        if json_format:
            payload["format"] = "json"

        try:
            response = requests.post(f"{self.base_url}/api/generate", json=payload, timeout=60)
            if response.status_code == 200:
                return response.json().get("response", "")
            else:
                logger.error(f"Ollama error status {response.status_code}: {response.text}")
                return ""
        except Exception as e:
            logger.error(f"Ollama request failed: {str(e)}")
            return ""

    def get_embeddings(self, text: str) -> List[float]:
        """
        Queries Ollama to get embedding vectors.
        """
        payload = {
            "model": self.embedding_model,
            "prompt": text
        }
        try:
            response = requests.post(f"{self.base_url}/api/embeddings", json=payload, timeout=10)
            if response.status_code == 200:
                return response.json().get("embedding", [])
            else:
                logger.error(f"Ollama embeddings error status {response.status_code}: {response.text}")
                return []
        except Exception as e:
            logger.error(f"Ollama embedding request failed: {str(e)}")
            return []

ollama_client = OllamaClient()
