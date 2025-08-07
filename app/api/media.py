from fastapi import APIRouter, HTTPException, UploadFile, File
from app.models.requests import MediaProcessingRequest
from app.models.responses import MediaProcessingResponse
from app.services.media_processor import media_processor_service
import uuid

router = APIRouter()

@router.post("/process", response_model=MediaProcessingResponse)
async def process_media(request: MediaProcessingRequest):
    """
    Process media files (images, videos) with various operations
    """
    try:
        processed_url = await media_processor_service.process_media(
            request.file_url,
            request.operations,
            request.output_format
        )
        
        return MediaProcessingResponse(
            success=True,
            processed_url=processed_url,
            original_url=request.file_url,
            operations_applied=request.operations,
            file_size_reduction=None  # TODO: Calculate size reduction
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/upload")
async def upload_media(file: UploadFile = File(...)):
    """
    Upload a media file for processing
    """
    try:
        file_id = str(uuid.uuid4())
        file_url = await media_processor_service.upload_file(file, file_id)
        
        return {
            "success": True,
            "file_id": file_id,
            "file_url": file_url,
            "filename": file.filename,
            "content_type": file.content_type
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/process-image")
async def process_image(
    file: UploadFile = File(...),
    operations: str = "resize,compress"  # Comma-separated operations
):
    """
    Process image with specific operations
    """
    try:
        file_id = str(uuid.uuid4())
        operations_list = [op.strip() for op in operations.split(",")]
        
        processed_url = await media_processor_service.process_image(
            file, 
            file_id, 
            operations_list
        )
        
        return {
            "success": True,
            "processed_url": processed_url,
            "file_id": file_id,
            "operations_applied": operations_list
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/process-video")
async def process_video(
    file: UploadFile = File(...),
    operations: str = "compress,resize"  # Comma-separated operations
):
    """
    Process video with specific operations
    """
    try:
        file_id = str(uuid.uuid4())
        operations_list = [op.strip() for op in operations.split(",")]
        
        processed_url = await media_processor_service.process_video(
            file, 
            file_id, 
            operations_list
        )
        
        return {
            "success": True,
            "processed_url": processed_url,
            "file_id": file_id,
            "operations_applied": operations_list
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{file_id}")
async def delete_media(file_id: str):
    """
    Delete a processed media file
    """
    try:
        success = await media_processor_service.delete_file(file_id)
        return {"success": success, "message": f"File {file_id} deleted"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) 