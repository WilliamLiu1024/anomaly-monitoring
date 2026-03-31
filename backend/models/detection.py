"""Detection models."""

from typing import List, Optional

from pydantic import BaseModel, Field


class DetectionResult(BaseModel):
    """Single detection result."""

    class_name: str = Field(..., description="Class name of detected object")
    confidence: float = Field(..., description="Detection confidence score")
    x1: float = Field(..., description="Bounding box left coordinate")
    y1: float = Field(..., description="Bounding box top coordinate")
    x2: float = Field(..., description="Bounding box right coordinate")
    y2: float = Field(..., description="Bounding box bottom coordinate")
    is_anomaly: bool = Field(default=False, description="Whether this is an anomaly")


class DetectionResponse(BaseModel):
    """Response for detection API."""

    success: bool = Field(..., description="Whether detection succeeded")
    image_width: int = Field(..., description="Image width")
    image_height: int = Field(..., description="Image height")
    detections: List[DetectionResult] = Field(
        default_factory=list, description="List of detections"
    )
    error: Optional[str] = Field(None, description="Error message if failed")


class StreamConfig(BaseModel):
    """Stream configuration."""

    stream_url: str = Field(..., description="Video stream URL")
    fps: int = Field(default=5, description="Processing frames per second")
    detection_threshold: float = Field(
        default=0.5, description="Detection confidence threshold"
    )
