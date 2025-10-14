"""
AI Provider system with graceful degradation
Supports OpenAI, Anthropic, LocalAI, and offline modes
"""

import asyncio
import logging
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List, Union
from enum import Enum
import httpx
import json
from sentence_transformers import SentenceTransformer
import numpy as np

from app.core.config import settings

logger = logging.getLogger(__name__)


class AIProviderType(Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    LOCALAI = "localai"
    NONE = "none"


class AIProvider(ABC):
    """Abstract base class for AI providers"""
    
    _instance: Optional['AIProvider'] = None
    _provider_type: AIProviderType = AIProviderType.NONE
    _is_available: bool = False
    
    @classmethod
    async def initialize(cls) -> 'AIProvider':
        """Initialize the AI provider based on configuration"""
        if cls._instance is None:
            provider_type = AIProviderType(settings.AI_PROVIDER.lower())
            
            if provider_type == AIProviderType.OPENAI and settings.OPENAI_API_KEY:
                cls._instance = OpenAIProvider()
            elif provider_type == AIProviderType.ANTHROPIC and settings.ANTHROPIC_API_KEY:
                cls._instance = AnthropicProvider()
            elif provider_type == AIProviderType.LOCALAI and settings.LOCALAI_URL:
                cls._instance = LocalAIProvider()
            else:
                cls._instance = OfflineProvider()
            
            await cls._instance._initialize()
            cls._provider_type = provider_type
            cls._is_available = cls._instance.is_available()
            
            logger.info(f"AI Provider initialized: {provider_type.value}, Available: {cls._is_available}")
        
        return cls._instance
    
    @classmethod
    def get_instance(cls) -> 'AIProvider':
        """Get the current AI provider instance"""
        if cls._instance is None:
            raise RuntimeError("AI Provider not initialized. Call initialize() first.")
        return cls._instance
    
    @classmethod
    def is_available(cls) -> bool:
        """Check if AI provider is available"""
        return cls._is_available
    
    @abstractmethod
    async def _initialize(self):
        """Initialize the provider"""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if this provider is available"""
        pass
    
    @abstractmethod
    async def generate_text(self, prompt: str, **kwargs) -> str:
        """Generate text from prompt"""
        pass
    
    @abstractmethod
    async def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for texts"""
        pass
    
    @abstractmethod
    async def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment of text"""
        pass
    
    @abstractmethod
    async def suggest_continuity_fixes(self, story_context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Suggest continuity fixes for story"""
        pass


class OpenAIProvider(AIProvider):
    """OpenAI API provider"""
    
    def __init__(self):
        self.api_key = settings.OPENAI_API_KEY
        self.base_url = "https://api.openai.com/v1"
        self.client = None
    
    async def _initialize(self):
        """Initialize OpenAI client"""
        try:
            self.client = httpx.AsyncClient(
                base_url=self.base_url,
                headers={"Authorization": f"Bearer {self.api_key}"},
                timeout=30.0
            )
            # Test the connection
            await self.client.get("/models")
            logger.info("OpenAI provider initialized successfully")
        except Exception as e:
            logger.error(f"OpenAI initialization failed: {e}")
            self.client = None
    
    def is_available(self) -> bool:
        return self.client is not None
    
    async def generate_text(self, prompt: str, **kwargs) -> str:
        """Generate text using OpenAI API"""
        if not self.is_available():
            return "AI not available"
        
        try:
            response = await self.client.post(
                "/chat/completions",
                json={
                    "model": kwargs.get("model", "gpt-3.5-turbo"),
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": kwargs.get("max_tokens", 1000),
                    "temperature": kwargs.get("temperature", 0.7)
                }
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]
        except Exception as e:
            logger.error(f"OpenAI text generation failed: {e}")
            return "AI generation failed"
    
    async def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings using OpenAI API"""
        if not self.is_available():
            return self._fallback_embeddings(texts)
        
        try:
            response = await self.client.post(
                "/embeddings",
                json={
                    "model": "text-embedding-ada-002",
                    "input": texts
                }
            )
            response.raise_for_status()
            data = response.json()
            return [item["embedding"] for item in data["data"]]
        except Exception as e:
            logger.error(f"OpenAI embeddings failed: {e}")
            return self._fallback_embeddings(texts)
    
    async def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment using OpenAI"""
        if not self.is_available():
            return self._fallback_sentiment(text)
        
        prompt = f"Analyze the sentiment of this text and return a JSON response with 'sentiment_score' (-1 to 1), 'emotional_tone' (string), and 'confidence' (0 to 1):\n\n{text}"
        
        try:
            response_text = await self.generate_text(prompt, max_tokens=200)
            return json.loads(response_text)
        except Exception as e:
            logger.error(f"OpenAI sentiment analysis failed: {e}")
            return self._fallback_sentiment(text)
    
    async def suggest_continuity_fixes(self, story_context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Suggest continuity fixes using OpenAI"""
        if not self.is_available():
            return []
        
        prompt = f"Analyze this story context for continuity issues and suggest fixes. Return a JSON array of suggestions:\n\n{json.dumps(story_context, indent=2)}"
        
        try:
            response_text = await self.generate_text(prompt, max_tokens=500)
            return json.loads(response_text)
        except Exception as e:
            logger.error(f"OpenAI continuity analysis failed: {e}")
            return []
    
    def _fallback_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Fallback to local embeddings"""
        try:
            model = SentenceTransformer(settings.EMBEDDING_MODEL)
            embeddings = model.encode(texts)
            return embeddings.tolist()
        except Exception as e:
            logger.error(f"Fallback embeddings failed: {e}")
            return [[0.0] * settings.VECTOR_DIMENSION for _ in texts]


class AnthropicProvider(AIProvider):
    """Anthropic Claude API provider"""
    
    def __init__(self):
        self.api_key = settings.ANTHROPIC_API_KEY
        self.client = None
    
    async def _initialize(self):
        """Initialize Anthropic client"""
        try:
            self.client = httpx.AsyncClient(
                base_url="https://api.anthropic.com/v1",
                headers={
                    "x-api-key": self.api_key,
                    "Content-Type": "application/json",
                    "anthropic-version": "2023-06-01"
                },
                timeout=30.0
            )
            logger.info("Anthropic provider initialized successfully")
        except Exception as e:
            logger.error(f"Anthropic initialization failed: {e}")
            self.client = None
    
    def is_available(self) -> bool:
        return self.client is not None
    
    async def generate_text(self, prompt: str, **kwargs) -> str:
        """Generate text using Anthropic API"""
        if not self.is_available():
            return "AI not available"
        
        try:
            response = await self.client.post(
                "/messages",
                json={
                    "model": kwargs.get("model", "claude-3-sonnet-20240229"),
                    "max_tokens": kwargs.get("max_tokens", 1000),
                    "messages": [{"role": "user", "content": prompt}]
                }
            )
            response.raise_for_status()
            data = response.json()
            return data["content"][0]["text"]
        except Exception as e:
            logger.error(f"Anthropic text generation failed: {e}")
            return "AI generation failed"
    
    async def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings using Anthropic (fallback to local)"""
        return self._fallback_embeddings(texts)
    
    async def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment using Anthropic"""
        if not self.is_available():
            return self._fallback_sentiment(text)
        
        prompt = f"Analyze the sentiment of this text and return a JSON response with 'sentiment_score' (-1 to 1), 'emotional_tone' (string), and 'confidence' (0 to 1):\n\n{text}"
        
        try:
            response_text = await self.generate_text(prompt, max_tokens=200)
            return json.loads(response_text)
        except Exception as e:
            logger.error(f"Anthropic sentiment analysis failed: {e}")
            return self._fallback_sentiment(text)
    
    async def suggest_continuity_fixes(self, story_context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Suggest continuity fixes using Anthropic"""
        if not self.is_available():
            return []
        
        prompt = f"Analyze this story context for continuity issues and suggest fixes. Return a JSON array of suggestions:\n\n{json.dumps(story_context, indent=2)}"
        
        try:
            response_text = await self.generate_text(prompt, max_tokens=500)
            return json.loads(response_text)
        except Exception as e:
            logger.error(f"Anthropic continuity analysis failed: {e}")
            return []
    
    def _fallback_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Fallback to local embeddings"""
        try:
            model = SentenceTransformer(settings.EMBEDDING_MODEL)
            embeddings = model.encode(texts)
            return embeddings.tolist()
        except Exception as e:
            logger.error(f"Fallback embeddings failed: {e}")
            return [[0.0] * settings.VECTOR_DIMENSION for _ in texts]


class LocalAIProvider(AIProvider):
    """LocalAI provider for self-hosted models"""
    
    def __init__(self):
        self.base_url = settings.LOCALAI_URL
        self.client = None
    
    async def _initialize(self):
        """Initialize LocalAI client"""
        try:
            self.client = httpx.AsyncClient(
                base_url=self.base_url,
                timeout=60.0  # Local models might be slower
            )
            # Test the connection
            await self.client.get("/health")
            logger.info("LocalAI provider initialized successfully")
        except Exception as e:
            logger.error(f"LocalAI initialization failed: {e}")
            self.client = None
    
    def is_available(self) -> bool:
        return self.client is not None
    
    async def generate_text(self, prompt: str, **kwargs) -> str:
        """Generate text using LocalAI"""
        if not self.is_available():
            return "AI not available"
        
        try:
            response = await self.client.post(
                "/v1/chat/completions",
                json={
                    "model": kwargs.get("model", "gpt-3.5-turbo"),
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": kwargs.get("max_tokens", 1000),
                    "temperature": kwargs.get("temperature", 0.7)
                }
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]
        except Exception as e:
            logger.error(f"LocalAI text generation failed: {e}")
            return "AI generation failed"
    
    async def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings using LocalAI"""
        if not self.is_available():
            return self._fallback_embeddings(texts)
        
        try:
            response = await self.client.post(
                "/v1/embeddings",
                json={
                    "model": "text-embedding-ada-002",
                    "input": texts
                }
            )
            response.raise_for_status()
            data = response.json()
            return [item["embedding"] for item in data["data"]]
        except Exception as e:
            logger.error(f"LocalAI embeddings failed: {e}")
            return self._fallback_embeddings(texts)
    
    async def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment using LocalAI"""
        if not self.is_available():
            return self._fallback_sentiment(text)
        
        prompt = f"Analyze the sentiment of this text and return a JSON response with 'sentiment_score' (-1 to 1), 'emotional_tone' (string), and 'confidence' (0 to 1):\n\n{text}"
        
        try:
            response_text = await self.generate_text(prompt, max_tokens=200)
            return json.loads(response_text)
        except Exception as e:
            logger.error(f"LocalAI sentiment analysis failed: {e}")
            return self._fallback_sentiment(text)
    
    async def suggest_continuity_fixes(self, story_context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Suggest continuity fixes using LocalAI"""
        if not self.is_available():
            return []
        
        prompt = f"Analyze this story context for continuity issues and suggest fixes. Return a JSON array of suggestions:\n\n{json.dumps(story_context, indent=2)}"
        
        try:
            response_text = await self.generate_text(prompt, max_tokens=500)
            return json.loads(response_text)
        except Exception as e:
            logger.error(f"LocalAI continuity analysis failed: {e}")
            return []
    
    def _fallback_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Fallback to local embeddings"""
        try:
            model = SentenceTransformer(settings.EMBEDDING_MODEL)
            embeddings = model.encode(texts)
            return embeddings.tolist()
        except Exception as e:
            logger.error(f"Fallback embeddings failed: {e}")
            return [[0.0] * settings.VECTOR_DIMENSION for _ in texts]


class OfflineProvider(AIProvider):
    """Offline provider with local models only"""
    
    def __init__(self):
        self.embedding_model = None
    
    async def _initialize(self):
        """Initialize offline models"""
        try:
            self.embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
            logger.info("Offline provider initialized successfully")
        except Exception as e:
            logger.error(f"Offline provider initialization failed: {e}")
            self.embedding_model = None
    
    def is_available(self) -> bool:
        return self.embedding_model is not None
    
    async def generate_text(self, prompt: str, **kwargs) -> str:
        """Offline text generation (placeholder)"""
        return "AI features not available in offline mode"
    
    async def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings using local model"""
        if not self.is_available():
            return [[0.0] * settings.VECTOR_DIMENSION for _ in texts]
        
        try:
            embeddings = self.embedding_model.encode(texts)
            return embeddings.tolist()
        except Exception as e:
            logger.error(f"Offline embeddings failed: {e}")
            return [[0.0] * settings.VECTOR_DIMENSION for _ in texts]
    
    async def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Basic sentiment analysis using local model"""
        return self._fallback_sentiment(text)
    
    async def suggest_continuity_fixes(self, story_context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Offline continuity analysis (placeholder)"""
        return []
    
    def _fallback_sentiment(self, text: str) -> Dict[str, Any]:
        """Basic sentiment analysis fallback"""
        # Simple keyword-based sentiment analysis
        positive_words = ["good", "great", "excellent", "amazing", "wonderful", "happy", "joy", "love"]
        negative_words = ["bad", "terrible", "awful", "horrible", "sad", "angry", "hate", "fear"]
        
        text_lower = text.lower()
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        if positive_count > negative_count:
            sentiment_score = 0.5
            emotional_tone = "positive"
        elif negative_count > positive_count:
            sentiment_score = -0.5
            emotional_tone = "negative"
        else:
            sentiment_score = 0.0
            emotional_tone = "neutral"
        
        return {
            "sentiment_score": sentiment_score,
            "emotional_tone": emotional_tone,
            "confidence": 0.3  # Low confidence for basic analysis
        }