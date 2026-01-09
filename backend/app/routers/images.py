import io

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

from ..config import ALLOWED_MIME_TYPES, MAX_UPLOAD_SIZE
from ..models import UploadResponse
from ..storage import StorageError, find_image_path, save_upload

router = APIRouter(tags=["images"])


@router.post("/api/upload", response_model=UploadResponse)
async def upload_image(file: UploadFile = File(...)) -> UploadResponse:
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(status_code=400, detail="Only JPEG and PNG files are allowed")

    data = await file.read()
    if len(data) > MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=413, detail="File exceeds 10MB limit")

    try:
        image_id = save_upload(data)
    except StorageError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return UploadResponse(id=image_id, url=f"/api/images/{image_id}")


@router.get("/api/images/{image_id}")
def get_image(image_id: str) -> FileResponse:
    try:
        path = find_image_path(image_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Image not found") from exc

    return FileResponse(path)
