from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
STORAGE_DIR = BASE_DIR / "storage"
ORIGINALS_DIR = STORAGE_DIR / "originals"
PROCESSED_DIR = STORAGE_DIR / "processed"

MAX_UPLOAD_SIZE = 10 * 1024 * 1024
ALLOWED_MIME_TYPES = {"image/jpeg", "image/png"}
ALLOWED_FORMATS = {"JPEG", "PNG"}

for directory in (STORAGE_DIR, ORIGINALS_DIR, PROCESSED_DIR):
    directory.mkdir(parents=True, exist_ok=True)
