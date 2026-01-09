import cv2
import numpy as np
from PIL import Image


def _to_cv(image: Image.Image) -> np.ndarray:
    rgb = image.convert("RGB")
    return cv2.cvtColor(np.array(rgb), cv2.COLOR_RGB2BGR)


def _to_pil(array: np.ndarray) -> Image.Image:
    rgb = cv2.cvtColor(array, cv2.COLOR_BGR2RGB)
    return Image.fromarray(rgb)


def edge_detect(image: Image.Image, method: str, low_threshold: int | None, high_threshold: int | None, ksize: int | None) -> Image.Image:
    bgr = _to_cv(image)
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)

    if method == "canny":
        if low_threshold is None or high_threshold is None:
            raise ValueError("low_threshold and high_threshold are required for canny")
        edges = cv2.Canny(gray, low_threshold, high_threshold)
    elif method == "sobel":
        kernel = ksize or 3
        if kernel % 2 == 0:
            raise ValueError("ksize must be odd for sobel")
        grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=kernel)
        grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=kernel)
        magnitude = cv2.magnitude(grad_x, grad_y)
        edges = np.uint8(np.clip(magnitude, 0, 255))
    else:
        raise ValueError("Unsupported edge detection method")

    edges_bgr = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
    return _to_pil(edges_bgr)
