"""Detection API endpoints."""

import base64
import io
from pathlib import Path
from typing import List

from fastapi import APIRouter, File, HTTPException, UploadFile
from PIL import Image

from backend.models.detection import DetectionResponse, DetectionResult
from backend.services.detector import AnomalyDetector

router = APIRouter()

detector = AnomalyDetector()


@router.post("/detect", response_model=DetectionResponse)
async def detect_anomalies(file: UploadFile = File(...)):
    """Detect anomalies in uploaded image."""
    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))

        results = detector.detect(image)

        return DetectionResponse(
            success=True,
            image_width=image.width,
            image_height=image.height,
            detections=results,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Detection failed: {str(e)}")


@router.post("/detect/base64", response_model=DetectionResponse)
async def detect_anomalies_base64(image_data: str):
    """Detect anomalies from base64 encoded image."""
    try:
        image_bytes = base64.b64decode(image_data)
        image = Image.open(io.BytesIO(image_bytes))

        results = detector.detect(image)

        return DetectionResponse(
            success=True,
            image_width=image.width,
            image_height=image.height,
            detections=results,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Detection failed: {str(e)}")


@router.get("/detect/classes")
async def get_detection_classes():
    """Get available detection classes."""
    return {
        "classes": detector.get_classes(),
        "anomaly_classes": detector.get_anomaly_classes(),
    }
