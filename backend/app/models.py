from typing import Annotated, List, Literal, Union

from pydantic import BaseModel, Field, conint, confloat, validator


class GrayscaleOp(BaseModel):
    op: Literal["grayscale"]


class BrightnessOp(BaseModel):
    op: Literal["brightness"]
    factor: confloat(ge=0.1, le=3.0)


class BlurOp(BaseModel):
    op: Literal["blur"]
    radius: confloat(ge=0.0, le=30.0)


class EdgeDetectOp(BaseModel):
    op: Literal["edge_detect"]
    method: Literal["canny", "sobel"]
    low_threshold: conint(ge=0, le=255) | None = None
    high_threshold: conint(ge=0, le=255) | None = None
    ksize: conint(ge=1, le=31) | None = None

    @validator("high_threshold", always=True)
    def validate_thresholds(cls, value, values):
        if values.get("method") != "canny":
            return value
        low = values.get("low_threshold")
        if value is None and low is None:
            raise ValueError("low_threshold and high_threshold are required for canny")
        if value is None or low is None:
            raise ValueError("Both low_threshold and high_threshold are required for canny")
        if value < low:
            raise ValueError("high_threshold must be >= low_threshold")
        return value


class ResizeOp(BaseModel):
    op: Literal["resize"]
    width: conint(ge=1, le=8000)
    height: conint(ge=1, le=8000)


class RotateOp(BaseModel):
    op: Literal["rotate"]
    angle: Literal[0, 90, 180, 270]


class CropOp(BaseModel):
    op: Literal["crop"]
    x: conint(ge=0)
    y: conint(ge=0)
    width: conint(ge=1)
    height: conint(ge=1)


Operation = Annotated[
    Union[GrayscaleOp, BrightnessOp, BlurOp, EdgeDetectOp, ResizeOp, RotateOp, CropOp],
    Field(discriminator="op"),
]


class PipelineModel(BaseModel):
    steps: List[Operation] = Field(default_factory=list)


class PipelineRequest(BaseModel):
    image_id: str
    pipeline: PipelineModel


class UploadResponse(BaseModel):
    id: str
    url: str


class ApplyResponse(BaseModel):
    id: str
    url: str
