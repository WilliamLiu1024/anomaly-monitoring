"""Stream processing API endpoints."""

import asyncio
import base64
import io
import json
from pathlib import Path

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse
from PIL import Image

from backend.services.detector import AnomalyDetector

router = APIRouter()

detector = AnomalyDetector()


@router.websocket("/ws/detect")
async def websocket_detection(websocket: WebSocket):
    """WebSocket endpoint for real-time detection."""
    await websocket.accept()

    try:
        while True:
            data = await websocket.receive_text()

            try:
                message = json.loads(data)

                if message.get("type") == "frame":
                    image_data = message.get("data", "")
                    image_bytes = base64.b64decode(image_data)
                    image = Image.open(io.BytesIO(image_bytes))

                    results = detector.detect(image)

                    await websocket.send_json(
                        {
                            "type": "results",
                            "detections": [
                                {
                                    "class": d.class_name,
                                    "confidence": d.confidence,
                                    "bbox": [d.x1, d.y1, d.x2, d.y2],
                                }
                                for d in results
                            ],
                        }
                    )

            except Exception as e:
                await websocket.send_json(
                    {
                        "type": "error",
                        "message": str(e),
                    }
                )

    except WebSocketDisconnect:
        pass


@router.post("/stream/analyze")
async def analyze_video_frame(file: bytes = None):
    """Analyze a single video frame."""
    if not file:
        raise HTTPException(status_code=400, detail="No frame data provided")

    try:
        image = Image.open(io.BytesIO(file))
        results = detector.detect(image)

        return {
            "success": True,
            "detections": [
                {
                    "class": d.class_name,
                    "confidence": d.confidence,
                    "bbox": [d.x1, d.y1, d.x2, d.y2],
                }
                for d in results
            ],
            "anomaly_count": len(results),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
