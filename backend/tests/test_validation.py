import pytest
from pydantic import ValidationError

from app.models import PipelineModel


def test_brightness_range_validation():
    with pytest.raises(ValidationError):
        PipelineModel(steps=[{"op": "brightness", "factor": 0.0}])


def test_edge_detect_requires_thresholds_for_canny():
    with pytest.raises(ValidationError):
        PipelineModel(steps=[{"op": "edge_detect", "method": "canny"}])


def test_rotate_angle_validation():
    with pytest.raises(ValidationError):
        PipelineModel(steps=[{"op": "rotate", "angle": 45}])
