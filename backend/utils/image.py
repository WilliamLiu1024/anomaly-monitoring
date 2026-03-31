"""Image processing utilities."""

import base64
import io
from typing import Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def image_to_base64(image: Image.Image, format: str = "JPEG") -> str:
    """Convert PIL Image to base64 string.

    Args:
        image: PIL Image to convert.
        format: Output format (JPEG, PNG, etc.).

    Returns:
        Base64 encoded string of the image.
    """
    buffer = io.BytesIO()
    image.save(buffer, format=format)
    return base64.b64encode(buffer.getvalue()).decode()


def base64_to_image(data: str) -> Image.Image:
    """Convert base64 string to PIL Image.

    Args:
        data: Base64 encoded image string.

    Returns:
        PIL Image object.
    """
    image_bytes = base64.b64decode(data)
    return Image.open(io.BytesIO(image_bytes))


def draw_bounding_boxes(
    image: Image.Image,
    boxes: list,
    labels: list = None,
    colors: dict = None,
) -> Image.Image:
    """Draw bounding boxes on an image.

    Args:
        image: PIL Image to draw on.
        boxes: List of bounding boxes [(x1, y1, x2, y2), ...].
        labels: Optional list of labels for each box.
        colors: Optional dict of class -> color mappings.

    Returns:
        Image with drawn boxes.
    """
    draw = ImageDraw.Draw(image)

    if colors is None:
        colors = {
            "anomaly": (255, 0, 0),
            "normal": (0, 255, 0),
        }

    try:
        font = ImageFont.truetype("arial.ttf", 16)
    except:
        font = ImageFont.load_default()

    for i, box in enumerate(boxes):
        x1, y1, x2, y2 = box
        is_anomaly = labels[i].get("is_anomaly", False) if labels else False

        color = colors.get("anomaly") if is_anomaly else colors.get("normal")

        draw.rectangle([x1, y1, x2, y2], outline=color, width=3)

        if labels:
            label = labels[i].get("class", "")
            draw.text((x1, y1 - 20), label, fill=color, font=font)

    return image


def resize_image(
    image: Image.Image,
    max_size: Tuple[int, int] = (1920, 1080),
) -> Image.Image:
    """Resize image while maintaining aspect ratio.

    Args:
        image: PIL Image to resize.
        max_size: Maximum (width, height).

    Returns:
        Resized image.
    """
    image.thumbnail(max_size, Image.Resampling.LANCZOS)
    return image


def normalize_bbox(
    bbox: list,
    image_width: int,
    image_height: int,
    normalized: bool = True,
) -> list:
    """Normalize or denormalize bounding box coordinates.

    Args:
        bbox: Bounding box [x1, y1, x2, y2].
        image_width: Image width.
        image_height: Image height.
        normalized: If True, normalize to [0, 1]. If False, denormalize to pixel coords.

    Returns:
        Normalized/denormalized bounding box.
    """
    if normalized:
        return [
            bbox[0] / image_width,
            bbox[1] / image_height,
            bbox[2] / image_width,
            bbox[3] / image_height,
        ]
    else:
        return [
            bbox[0] * image_width,
            bbox[1] * image_height,
            bbox[2] * image_width,
            bbox[3] * image_height,
        ]
