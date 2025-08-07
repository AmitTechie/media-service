from pydantic import BaseModel, validator
from typing import List, Optional
from enum import Enum

class VoiceType(str, Enum):
    NEURAL2 = "neural2"
    STANDARD = "standard"

class TextImprovementRequest(BaseModel):
    text: str
    target_language: str
    content_type: str = "general"  # "title", "body", "short_title"
    
    @validator('target_language')
    def validate_language(cls, v):
        supported_languages = [
            "en", "hi", "bn", "mr", "te", "ta", "gu", "ur", "kn", 
            "or", "ml", "pa", "fr", "es", "de", "zh"
        ]
        if v not in supported_languages:
            raise ValueError(f'Unsupported language: {v}')
        return v

class SummarizationRequest(BaseModel):
    content: str
    language: str = "en"
    max_length: Optional[int] = 800
    
    @validator('language')
    def validate_language(cls, v):
        supported_languages = [
            "en", "hi", "bn", "mr", "te", "ta", "gu", "ur", "kn", 
            "or", "ml", "pa", "fr", "es", "de", "zh"
        ]
        if v not in supported_languages:
            raise ValueError(f'Unsupported language: {v}')
        return v

class AudioGenerationRequest(BaseModel):
    text: str
    language: str = "en"
    voice_type: VoiceType = VoiceType.NEURAL2
    
    @validator('language')
    def validate_language(cls, v):
        supported_languages = [
            "en", "hi", "bn", "mr", "te", "ta", "gu", "ur", "kn", 
            "or", "ml", "pa", "fr", "es", "de", "zh"
        ]
        if v not in supported_languages:
            raise ValueError(f'Unsupported language: {v}')
        return v

class ContentAppropriatenessRequest(BaseModel):
    text: str
    language: str = "en"
    
    @validator('language')
    def validate_language(cls, v):
        supported_languages = [
            "en", "hi", "bn", "mr", "te", "ta", "gu", "ur", "kn", 
            "or", "ml", "pa", "fr", "es", "de", "zh"
        ]
        if v not in supported_languages:
            raise ValueError(f'Unsupported language: {v}')
        return v

class MediaProcessingRequest(BaseModel):
    file_url: str
    operations: List[str]  # ["resize", "compress", "watermark", etc.]
    output_format: Optional[str] = None 