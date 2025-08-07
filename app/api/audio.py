from fastapi import APIRouter, HTTPException
from app.models.requests import AudioGenerationRequest
from app.models.responses import AudioGenerationResponse
from app.services.audio_processor import audio_processor_service
import uuid

router = APIRouter()

@router.post("/generate", response_model=AudioGenerationResponse)
async def generate_audio(request: AudioGenerationRequest):
    """
    Generate audio from text using Google Cloud Text-to-Speech
    """
    try:
        # Generate unique audio ID
        audio_id = str(uuid.uuid4())
        
        # Generate audio
        audio_url = await audio_processor_service.generate_and_upload_audio(
            request.text,
            request.language,
            request.voice_type.value,
            audio_id
        )
        
        return AudioGenerationResponse(
            success=True,
            audio_url=audio_url,
            audio_id=audio_id,
            text_length=len(request.text),
            language=request.language,
            voice_type=request.voice_type.value
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{audio_id}")
async def get_audio_info(audio_id: str):
    """
    Get information about a generated audio file
    """
    try:
        audio_info = await audio_processor_service.get_audio_info(audio_id)
        return audio_info
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{audio_id}")
async def delete_audio(audio_id: str):
    """
    Delete a generated audio file
    """
    try:
        success = await audio_processor_service.delete_audio(audio_id)
        return {"success": success, "message": f"Audio {audio_id} deleted"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/batch-generate")
async def batch_generate_audio(requests: list[AudioGenerationRequest]):
    """
    Generate multiple audio files in batch
    """
    try:
        results = []
        for request in requests:
            audio_id = str(uuid.uuid4())
            audio_url = await audio_processor_service.generate_and_upload_audio(
                request.text,
                request.language,
                request.voice_type.value,
                audio_id
            )
            
            results.append(AudioGenerationResponse(
                success=True,
                audio_url=audio_url,
                audio_id=audio_id,
                text_length=len(request.text),
                language=request.language,
                voice_type=request.voice_type.value
            ))
        
        return {"success": True, "results": results}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) 