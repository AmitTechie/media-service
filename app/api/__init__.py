from fastapi import APIRouter
from .text import router as text_router
from .audio import router as audio_router
from .media import router as media_router

# Create main router
router = APIRouter()

# Include all sub-routers with appropriate prefixes and tags
router.include_router(text_router, prefix="/text", tags=["Text Processing"])
router.include_router(audio_router, prefix="/audio", tags=["Audio Generation"])
router.include_router(media_router, prefix="/media", tags=["Media Processing"]) 