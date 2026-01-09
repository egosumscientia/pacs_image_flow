# pacs_image_flow

pacs_image_flow is a web-based image processing and automation system. Upload an image, define a pipeline of transformations, preview the result, and save processed outputs — all with a simple REST API and a lightweight frontend.

## Architecture
- **Backend**: FastAPI service that validates uploads, executes pipelines, and stores images on disk.
- **Frontend**: Static HTML/CSS/JS UI that builds pipelines and calls the API.
- **Storage**: Local filesystem only (no database, no auth).

## Setup
### Backend
```bash
cd backend
python -m venv .venv
. .venv/Scripts/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
python -m http.server 5173
```
Open `http://localhost:5173` in your browser. The frontend expects the API at `http://localhost:8000`.

## API Overview
- `POST /api/upload` — upload a JPEG/PNG (max 10MB)
- `GET /api/images/{id}` — retrieve original or processed image
- `POST /api/preview` — run pipeline in memory and return PNG
- `POST /api/apply` — run pipeline, save output, and return ID

Pipeline body example:
```json
{
  "image_id": "<id>",
  "pipeline": {
    "steps": [
      {"op": "grayscale"},
      {"op": "brightness", "factor": 1.3},
      {"op": "edge_detect", "method": "sobel", "ksize": 3}
    ]
  }
}
```
