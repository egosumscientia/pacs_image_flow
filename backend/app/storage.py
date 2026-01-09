import io
import uuid
from pathlib import Path

from PIL import Image, UnidentifiedImageError

from .config import ALLOWED_FORMATS, ORIGINALS_DIR, PROCESSED_DIR


class StorageError(Exception):
    pass


def _save_image(image: Image.Image, directory: Path, ext: str) -> str:
    image_id = uuid.uuid4().hex
    filename = f"{image_id}.{ext.lower()}"
    path = directory / filename
    image.save(path)
    return image_id


def verify_and_load(data: bytes) -> Image.Image:
    try:
        with Image.open(io.BytesIO(data)) as img:
            img.verify()
        image = Image.open(io.BytesIO(data))
        image.load()
    except (UnidentifiedImageError, OSError) as exc:
        raise StorageError("Invalid or corrupted image") from exc

    if image.format not in ALLOWED_FORMATS:
        raise StorageError("Only JPEG and PNG images are allowed")

    return image


def save_upload(data: bytes) -> str:
    image = verify_and_load(data)
    ext = "jpg" if image.format == "JPEG" else "png"
    return _save_image(image, ORIGINALS_DIR, ext)


def save_processed(image: Image.Image) -> str:
    if image.mode not in ("RGB", "RGBA"):
        image = image.convert("RGB")
    return _save_image(image, PROCESSED_DIR, "png")


def find_image_path(image_id: str) -> Path:
    for directory in (ORIGINALS_DIR, PROCESSED_DIR):
        matches = list(directory.glob(f"{image_id}.*"))
        if matches:
            return matches[0]
    raise FileNotFoundError("Image not found")
