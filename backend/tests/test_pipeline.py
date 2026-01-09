from PIL import Image

from app.models import PipelineModel
from app.processing.pipeline import apply_pipeline


def test_pipeline_sequential_processing():
    image = Image.new("RGB", (64, 32), color=(10, 20, 30))
    pipeline = PipelineModel(
        steps=[
            {"op": "grayscale"},
            {"op": "resize", "width": 32, "height": 16},
            {"op": "rotate", "angle": 90},
        ]
    )

    result = apply_pipeline(image, pipeline)

    assert result.size == (16, 32)
    assert result.mode == "RGB"


def test_pipeline_crop_then_blur():
    image = Image.new("RGB", (100, 100), color=(255, 0, 0))
    pipeline = PipelineModel(
        steps=[
            {"op": "crop", "x": 10, "y": 10, "width": 50, "height": 40},
            {"op": "blur", "radius": 2.5},
        ]
    )

    result = apply_pipeline(image, pipeline)

    assert result.size == (50, 40)
