from fastapi import APIRouter, HTTPException
from app.models.requests import (
    TextImprovementRequest, 
    SummarizationRequest, 
    ContentAppropriatenessRequest
)
from app.models.responses import (
    TextImprovementResponse, 
    SummarizationResponse, 
    ContentAppropriatenessResponse
)
from app.services.text_processor import text_processor_service

router = APIRouter()

@router.post("/improve", response_model=TextImprovementResponse)
async def improve_text(request: TextImprovementRequest):
    """
    Improve translated text using AI for better naturalness and accuracy
    """
    try:
        improved_text = await text_processor_service.improve_translation(
            request.text, 
            request.target_language, 
            request.content_type
        )
        
        return TextImprovementResponse(
            success=True,
            improved_text=improved_text,
            original_text=request.text,
            language=request.target_language,
            content_type=request.content_type
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/summarize", response_model=SummarizationResponse)
async def summarize_content(request: SummarizationRequest):
    """
    Generate AI-powered summary of content
    """
    try:
        summary = await text_processor_service.summarize_content(
            request.content, 
            request.language
        )
        
        return SummarizationResponse(
            success=True,
            summary=summary,
            original_length=len(request.content),
            summary_length=len(summary),
            language=request.language
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/check-appropriateness", response_model=ContentAppropriatenessResponse)
async def check_content_appropriateness(request: ContentAppropriatenessRequest):
    """
    Check if content is appropriate using AI moderation
    """
    try:
        result = await text_processor_service.check_appropriateness(
            request.text, 
            request.language
        )
        
        return ContentAppropriatenessResponse(
            success=True,
            is_appropriate=result["is_appropriate"],
            reason=result.get("reason"),
            confidence_score=result.get("confidence_score", 0.0),
            flagged_categories=result.get("flagged_categories", [])
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/improve-chunked")
async def improve_text_chunked(request: TextImprovementRequest):
    """
    Improve long text by processing it in chunks for better results
    """
    try:
        improved_text = await text_processor_service.improve_translation_chunked(
            request.text, 
            request.target_language, 
            request.content_type
        )
        
        return TextImprovementResponse(
            success=True,
            improved_text=improved_text,
            original_text=request.text,
            language=request.target_language,
            content_type=request.content_type
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) 