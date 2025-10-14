"""
AI integration endpoints
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Dict, Any
import uuid

from app.core.database import get_db
from app.core.ai import AIProvider
from app.schemas.ai import AISuggestionRequest, AISuggestionResponse

router = APIRouter()


@router.post("/generate-text")
async def generate_text(
    prompt: str,
    max_tokens: int = 1000,
    temperature: float = 0.7,
    model: str = "gpt-3.5-turbo"
):
    """Generate text using AI"""
    ai_provider = AIProvider.get_instance()
    
    if not ai_provider.is_available():
        raise HTTPException(status_code=503, detail="AI features not available")
    
    try:
        generated_text = await ai_provider.generate_text(
            prompt=prompt,
            max_tokens=max_tokens,
            temperature=temperature,
            model=model
        )
        
        return {
            "generated_text": generated_text,
            "model_used": model,
            "tokens_used": len(generated_text.split())  # Rough estimate
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Text generation failed: {str(e)}")


@router.post("/embeddings")
async def generate_embeddings(
    texts: List[str]
):
    """Generate embeddings for texts"""
    ai_provider = AIProvider.get_instance()
    
    if not ai_provider.is_available():
        raise HTTPException(status_code=503, detail="AI features not available")
    
    try:
        embeddings = await ai_provider.generate_embeddings(texts)
        
        return {
            "embeddings": embeddings,
            "dimension": len(embeddings[0]) if embeddings else 0,
            "count": len(embeddings)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Embedding generation failed: {str(e)}")


@router.post("/sentiment")
async def analyze_sentiment(
    text: str
):
    """Analyze sentiment of text"""
    ai_provider = AIProvider.get_instance()
    
    if not ai_provider.is_available():
        raise HTTPException(status_code=503, detail="AI features not available")
    
    try:
        sentiment = await ai_provider.analyze_sentiment(text)
        
        return {
            "sentiment_score": sentiment.get("sentiment_score", 0.0),
            "emotional_tone": sentiment.get("emotional_tone", "neutral"),
            "confidence": sentiment.get("confidence", 0.5),
            "analysis_text": sentiment.get("analysis_text", "")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Sentiment analysis failed: {str(e)}")


@router.post("/continuity")
async def check_continuity(
    story_context: Dict[str, Any]
):
    """Check story continuity and suggest fixes"""
    ai_provider = AIProvider.get_instance()
    
    if not ai_provider.is_available():
        raise HTTPException(status_code=503, detail="AI features not available")
    
    try:
        suggestions = await ai_provider.suggest_continuity_fixes(story_context)
        
        return {
            "suggestions": suggestions,
            "context_analyzed": len(story_context),
            "ai_provider": ai_provider.__class__.__name__
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Continuity check failed: {str(e)}")


@router.post("/suggestions", response_model=AISuggestionResponse)
async def get_ai_suggestions(
    suggestion_request: AISuggestionRequest,
    db: AsyncSession = Depends(get_db)
):
    """Get AI suggestions for various story elements"""
    ai_provider = AIProvider.get_instance()
    
    if not ai_provider.is_available():
        raise HTTPException(status_code=503, detail="AI features not available")
    
    suggestions = {}
    
    try:
        if suggestion_request.suggestion_type in ["character", "all"]:
            # Character suggestions
            character_prompt = f"""
            Suggest improvements for this character:
            Name: {suggestion_request.context.get('name', 'Unknown')}
            Description: {suggestion_request.context.get('description', 'No description')}
            Personality: {suggestion_request.context.get('personality', 'Not specified')}
            
            Please suggest:
            1. Personality traits that would make them more interesting
            2. Motivations and goals
            3. Character flaws and strengths
            4. Potential character arcs
            """
            
            character_suggestions = await ai_provider.generate_text(character_prompt, max_tokens=300)
            suggestions["character"] = character_suggestions
        
        if suggestion_request.suggestion_type in ["plot", "all"]:
            # Plot suggestions
            plot_prompt = f"""
            Suggest improvements for this plot:
            Title: {suggestion_request.context.get('title', 'Untitled')}
            Description: {suggestion_request.context.get('description', 'No description')}
            Current events: {suggestion_request.context.get('events', [])}
            
            Please suggest:
            1. Plot twists that would add tension
            2. Missing story beats
            3. Pacing improvements
            4. Subplot ideas
            """
            
            plot_suggestions = await ai_provider.generate_text(plot_prompt, max_tokens=300)
            suggestions["plot"] = plot_suggestions
        
        if suggestion_request.suggestion_type in ["dialogue", "all"]:
            # Dialogue suggestions
            dialogue_prompt = f"""
            Suggest dialogue improvements for this scene:
            Characters: {suggestion_request.context.get('characters', [])}
            Setting: {suggestion_request.context.get('setting', 'Unknown')}
            Mood: {suggestion_request.context.get('mood', 'Neutral')}
            
            Please suggest:
            1. Character-appropriate dialogue
            2. Conflict escalation
            3. Emotional beats
            4. Subtext and implications
            """
            
            dialogue_suggestions = await ai_provider.generate_text(dialogue_prompt, max_tokens=300)
            suggestions["dialogue"] = dialogue_suggestions
        
        if suggestion_request.suggestion_type in ["worldbuilding", "all"]:
            # Worldbuilding suggestions
            world_prompt = f"""
            Suggest worldbuilding improvements:
            World type: {suggestion_request.context.get('world_type', 'Fantasy')}
            Current locations: {suggestion_request.context.get('locations', [])}
            Technology level: {suggestion_request.context.get('technology', 'Medieval')}
            
            Please suggest:
            1. Additional locations and their purposes
            2. Cultural details and customs
            3. Political systems and conflicts
            4. Magic systems or technology
            """
            
            world_suggestions = await ai_provider.generate_text(world_prompt, max_tokens=300)
            suggestions["worldbuilding"] = world_suggestions
        
        return AISuggestionResponse(
            suggestions=suggestions,
            suggestion_type=suggestion_request.suggestion_type,
            ai_provider=ai_provider.__class__.__name__,
            context_used=suggestion_request.context
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI suggestions failed: {str(e)}")


@router.get("/status")
async def get_ai_status():
    """Get AI provider status and capabilities"""
    ai_provider = AIProvider.get_instance()
    
    return {
        "available": ai_provider.is_available(),
        "provider_type": ai_provider.__class__.__name__,
        "capabilities": {
            "text_generation": ai_provider.is_available(),
            "embeddings": ai_provider.is_available(),
            "sentiment_analysis": ai_provider.is_available(),
            "continuity_checking": ai_provider.is_available()
        }
    }