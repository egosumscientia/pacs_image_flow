import io

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from ..models import ApplyResponse, PipelineRequest
from ..processing.pipeline import PipelineError, apply_pipeline
from ..storage import find_image_path, save_processed

router = APIRouter(tags=["process"])


def _load_image(image_id: str):
    from PIL import Image

    try:
        path = find_image_path(image_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Image not found") from exc

    try:
        with Image.open(path) as img:
            img.load()
            return img.copy()
    except OSError as exc:
        raise HTTPException(status_code=500, detail="Stored image is corrupted") from exc


@router.post("/api/preview")
def preview_pipeline(request: PipelineRequest):
    image = _load_image(request.image_id)

    try:
        processed = apply_pipeline(image, request.pipeline)
    except PipelineError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    buffer = io.BytesIO()
    processed.save(buffer, format="PNG")
    buffer.seek(0)
    return StreamingResponse(buffer, media_type="image/png")


@router.post("/api/apply", response_model=ApplyResponse)
def apply_pipeline_and_save(request: PipelineRequest) -> ApplyResponse:
    image = _load_image(request.image_id)

    try:
        processed = apply_pipeline(image, request.pipeline)
    except PipelineError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    image_id = save_processed(processed)
    return ApplyResponse(id=image_id, url=f"/api/images/{image_id}")
