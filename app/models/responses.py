from pydantic import BaseModel
from typing import Optional, List

class TextImprovementResponse(BaseModel):
    success: bool
    improved_text: str
    original_text: str
    language: str
    content_type: str

class SummarizationResponse(BaseModel):
    success: bool
    summary: str
    original_length: int
    summary_length: int
    language: str

class AudioGenerationResponse(BaseModel):
    success: bool
    audio_url: str
    audio_id: str
    text_length: int
    language: str
    voice_type: str

class ContentAppropriatenessResponse(BaseModel):
    success: bool
    is_appropriate: bool
    reason: Optional[str] = None
    confidence_score: float
    flagged_categories: List[str] = []

class MediaProcessingResponse(BaseModel):
    success: bool
    processed_url: str
    original_url: str
    operations_applied: List[str]
    file_size_reduction: Optional[float] = None

class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    error_code: Optional[str] = None 