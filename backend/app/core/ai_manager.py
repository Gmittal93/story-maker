import asyncio
import json
import hashlib
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
import httpx
from sentence_transformers import SentenceTransformer
import numpy as np

from app.core.config import settings
from app.core.database import AsyncSessionLocal
from app.models.ai_cache import AIAnalysisCache
from sqlalchemy import select, and_


class AIManager:
    def __init__(self):
        self.embedding_model = None
        self.available_providers = []
        self.is_initialized = False

    async def initialize(self):
        """Initialize AI models and check available providers"""
        try:
            # Initialize embedding model
            self.embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
            
            # Check available AI providers
            await self._check_providers()
            
            self.is_initialized = True
            print(f"AI Manager initialized. Available providers: {self.available_providers}")
            
        except Exception as e:
            print(f"AI Manager initialization failed: {e}")
            self.is_initialized = False

    async def _check_providers(self):
        """Check which AI providers are available"""
        providers = []
        
        # Check OpenAI
        if settings.OPENAI_API_KEY:
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.get(
                        "https://api.openai.com/v1/models",
                        headers={"Authorization": f"Bearer {settings.OPENAI_API_KEY}"},
                        timeout=5.0
                    )
                    if response.status_code == 200:
                        providers.append("openai")
            except:
                pass
        
        # Check Anthropic
        if settings.ANTHROPIC_API_KEY:
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.get(
                        "https://api.anthropic.com/v1/messages",
                        headers={"x-api-key": settings.ANTHROPIC_API_KEY},
                        timeout=5.0
                    )
                    if response.status_code in [200, 400]:  # 400 is OK for this check
                        providers.append("anthropic")
            except:
                pass
        
        # Check LocalAI
        if settings.LOCALAI_BASE_URL:
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.get(f"{settings.LOCALAI_BASE_URL}/v1/models", timeout=5.0)
                    if response.status_code == 200:
                        providers.append("localai")
            except:
                pass
        
        # Check Ollama
        if settings.OLLAMA_BASE_URL:
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.get(f"{settings.OLLAMA_BASE_URL}/api/tags", timeout=5.0)
                    if response.status_code == 200:
                        providers.append("ollama")
            except:
                pass
        
        self.available_providers = providers

    def is_available(self) -> bool:
        """Check if any AI providers are available"""
        return len(self.available_providers) > 0 and self.is_initialized

    async def generate_embedding(self, text: str) -> Optional[List[float]]:
        """Generate embedding for text"""
        if not self.embedding_model:
            return None
        
        try:
            embedding = self.embedding_model.encode(text)
            return embedding.tolist()
        except Exception as e:
            print(f"Embedding generation failed: {e}")
            return None

    async def analyze_with_ai(
        self,
        entity_type: str,
        entity_id: str,
        analysis_type: str,
        content: str,
        prompt: str
    ) -> Optional[Dict[str, Any]]:
        """Analyze content with AI and cache results"""
        if not self.is_available():
            return None
        
        # Check cache first
        content_hash = hashlib.sha256(content.encode()).hexdigest()
        cached_result = await self._get_cached_analysis(entity_type, entity_id, analysis_type, content_hash)
        if cached_result:
            return cached_result
        
        # Generate AI analysis
        result = await self._call_ai_provider(prompt, content)
        if result:
            # Cache the result
            await self._cache_analysis(entity_type, entity_id, analysis_type, content_hash, result)
            return result
        
        return None

    async def _get_cached_analysis(
        self,
        entity_type: str,
        entity_id: str,
        analysis_type: str,
        content_hash: str
    ) -> Optional[Dict[str, Any]]:
        """Get cached AI analysis"""
        async with AsyncSessionLocal() as session:
            stmt = select(AIAnalysisCache).where(
                and_(
                    AIAnalysisCache.entity_type == entity_type,
                    AIAnalysisCache.entity_id == entity_id,
                    AIAnalysisCache.analysis_type == analysis_type,
                    AIAnalysisCache.content_hash == content_hash,
                    AIAnalysisCache.expires_at > datetime.utcnow()
                )
            )
            result = await session.execute(stmt)
            cache_entry = result.scalar_one_or_none()
            
            if cache_entry:
                return cache_entry.result
            return None

    async def _cache_analysis(
        self,
        entity_type: str,
        entity_id: str,
        analysis_type: str,
        content_hash: str,
        result: Dict[str, Any]
    ):
        """Cache AI analysis result"""
        async with AsyncSessionLocal() as session:
            cache_entry = AIAnalysisCache(
                entity_type=entity_type,
                entity_id=entity_id,
                analysis_type=analysis_type,
                content_hash=content_hash,
                result=result,
                expires_at=datetime.utcnow() + timedelta(seconds=settings.AI_CACHE_TTL)
            )
            session.add(cache_entry)
            await session.commit()

    async def _call_ai_provider(self, prompt: str, content: str) -> Optional[Dict[str, Any]]:
        """Call the appropriate AI provider"""
        if not self.available_providers:
            return None
        
        # Use the first available provider
        provider = self.available_providers[0]
        
        try:
            if provider == "openai":
                return await self._call_openai(prompt, content)
            elif provider == "anthropic":
                return await self._call_anthropic(prompt, content)
            elif provider == "localai":
                return await self._call_localai(prompt, content)
            elif provider == "ollama":
                return await self._call_ollama(prompt, content)
        except Exception as e:
            print(f"AI provider {provider} failed: {e}")
            return None

    async def _call_openai(self, prompt: str, content: str) -> Optional[Dict[str, Any]]:
        """Call OpenAI API"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {settings.OPENAI_API_KEY}"},
                json={
                    "model": "gpt-3.5-turbo",
                    "messages": [
                        {"role": "system", "content": prompt},
                        {"role": "user", "content": content}
                    ],
                    "max_tokens": 1000,
                    "temperature": 0.7
                },
                timeout=30.0
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "content": result["choices"][0]["message"]["content"],
                    "provider": "openai",
                    "model": "gpt-3.5-turbo"
                }
        return None

    async def _call_anthropic(self, prompt: str, content: str) -> Optional[Dict[str, Any]]:
        """Call Anthropic API"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": settings.ANTHROPIC_API_KEY,
                    "Content-Type": "application/json",
                    "anthropic-version": "2023-06-01"
                },
                json={
                    "model": "claude-3-sonnet-20240229",
                    "max_tokens": 1000,
                    "messages": [
                        {"role": "user", "content": f"{prompt}\n\n{content}"}
                    ]
                },
                timeout=30.0
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "content": result["content"][0]["text"],
                    "provider": "anthropic",
                    "model": "claude-3-sonnet-20240229"
                }
        return None

    async def _call_localai(self, prompt: str, content: str) -> Optional[Dict[str, Any]]:
        """Call LocalAI API"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{settings.LOCALAI_BASE_URL}/v1/chat/completions",
                json={
                    "model": "gpt-3.5-turbo",
                    "messages": [
                        {"role": "system", "content": prompt},
                        {"role": "user", "content": content}
                    ],
                    "max_tokens": 1000,
                    "temperature": 0.7
                },
                timeout=30.0
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "content": result["choices"][0]["message"]["content"],
                    "provider": "localai",
                    "model": "gpt-3.5-turbo"
                }
        return None

    async def _call_ollama(self, prompt: str, content: str) -> Optional[Dict[str, Any]]:
        """Call Ollama API"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{settings.OLLAMA_BASE_URL}/api/generate",
                json={
                    "model": "llama2",
                    "prompt": f"{prompt}\n\n{content}",
                    "stream": False
                },
                timeout=60.0
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "content": result["response"],
                    "provider": "ollama",
                    "model": "llama2"
                }
        return None