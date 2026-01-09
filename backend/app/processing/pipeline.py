from PIL import Image

from ..models import (
    BlurOp,
    BrightnessOp,
    CropOp,
    EdgeDetectOp,
    GrayscaleOp,
    PipelineModel,
    ResizeOp,
    RotateOp,
)
from . import ops_opencv, ops_pillow


class PipelineError(Exception):
    pass


def apply_pipeline(image: Image.Image, pipeline: PipelineModel) -> Image.Image:
    current = image.copy()
    for step in pipeline.steps:
        if isinstance(step, GrayscaleOp):
            current = ops_pillow.grayscale(current)
        elif isinstance(step, BrightnessOp):
            current = ops_pillow.brightness(current, step.factor)
        elif isinstance(step, BlurOp):
            current = ops_pillow.blur(current, step.radius)
        elif isinstance(step, EdgeDetectOp):
            try:
                current = ops_opencv.edge_detect(
                    current,
                    step.method,
                    step.low_threshold,
                    step.high_threshold,
                    step.ksize,
                )
            except ValueError as exc:
                raise PipelineError(str(exc)) from exc
        elif isinstance(step, ResizeOp):
            current = ops_pillow.resize(current, step.width, step.height)
        elif isinstance(step, RotateOp):
            current = ops_pillow.rotate(current, step.angle)
        elif isinstance(step, CropOp):
            current = ops_pillow.crop(current, step.x, step.y, step.width, step.height)
        else:
            raise PipelineError("Unsupported operation")
    return current
