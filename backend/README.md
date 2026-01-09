# pacs_image_flow Backend

FastAPI service for image upload, processing pipelines, and file-based storage.

## Architecture
- **app/main.py**: FastAPI app and router registration.
- **app/routers/images.py**: Upload and image retrieval endpoints.
- **app/routers/process.py**: Preview/apply pipeline endpoints.
- **app/processing/**: Pipeline execution and operation implementations.
- **app/storage.py**: Filesystem persistence and image validation.

Images are stored on disk under `backend/storage/originals` and `backend/storage/processed`.

## Endpoints
- `POST /api/upload`
  - Form-data file field: `file`
  - Accepts JPEG and PNG up to 10MB
  - Response: `{ "id": "...", "url": "/api/images/{id}" }`

- `GET /api/images/{image_id}`
  - Returns the original or processed image file.

- `POST /api/preview`
  - Body: pipeline request (see format below)
  - Returns: processed image as PNG without saving

- `POST /api/apply`
  - Body: pipeline request (see format below)
  - Saves processed image and returns `{ "id": "...", "url": "/api/images/{id}" }`

## Pipeline Format
```json
{
  "image_id": "<id>",
  "pipeline": {
    "steps": [
      {"op": "grayscale"},
      {"op": "brightness", "factor": 1.2},
      {"op": "blur", "radius": 2.0},
      {"op": "edge_detect", "method": "canny", "low_threshold": 50, "high_threshold": 150},
      {"op": "resize", "width": 512, "height": 512},
      {"op": "rotate", "angle": 90},
      {"op": "crop", "x": 10, "y": 10, "width": 200, "height": 150}
    ]
  }
}
```

## Error Handling
- Validation errors return `400` with a specific message.
- Missing images return `404`.
- Invalid uploads return `400` or `413` when size exceeds 10MB.

## Run Locally
```bash
cd backend
python -m venv .venv
. .venv/Scripts/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
