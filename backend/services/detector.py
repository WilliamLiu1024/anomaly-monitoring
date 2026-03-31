"""Anomaly detection service using YOLOv8."""

import logging
from pathlib import Path
from typing import List, Optional

import numpy as np
from PIL import Image
from ultralytics import YOLO

from backend.models.detection import DetectionResult

logger = logging.getLogger(__name__)


class AnomalyDetector:
    """Anomaly detector using YOLOv8."""

    ANOMALY_CLASSES = {
        "flag": "旗帜",
        "person": "人员",
        "stick": "棍棒",
        "club": "棍棒",
        "knife": "刀具",
        "gun": "枪支",
        "backpack": "背包",
        "suspicious_object": "可疑物品",
    }

    ALL_CLASSES = [
        "person",
        "bicycle",
        "car",
        "motorcycle",
        "airplane",
        "bus",
        "train",
        "truck",
        "boat",
        "traffic light",
        "fire hydrant",
        "stop sign",
        "parking meter",
        "bench",
        "bird",
        "cat",
        "dog",
        "horse",
        "sheep",
        "cow",
        "elephant",
        "bear",
        "zebra",
        "giraffe",
        "backpack",
        "umbrella",
        "handbag",
        "tie",
        "suitcase",
        "frisbee",
        "skis",
        "snowboard",
        "sports ball",
        "kite",
        "baseball bat",
        "baseball glove",
        "skateboard",
        "surfboard",
        "tennis racket",
        "bottle",
        "wine glass",
        "cup",
        "fork",
        "knife",
        "spoon",
        "bowl",
        "banana",
        "apple",
        "sandwich",
        "orange",
        "broccoli",
        "carrot",
        "hot dog",
        "pizza",
        "donut",
        "cake",
        "chair",
        "couch",
        "potted plant",
        "bed",
        "dining table",
        "toilet",
        "tv",
        "laptop",
        "mouse",
        "remote",
        "keyboard",
        "cell phone",
        "microwave",
        "oven",
        "toaster",
        "sink",
        "refrigerator",
        "book",
        "clock",
        "vase",
        "scissors",
        "teddy bear",
        "hair drier",
        "toothbrush",
    ]

    def __init__(self, model_path: Optional[str] = None, confidence: float = 0.5):
        """Initialize the anomaly detector.

        Args:
            model_path: Path to YOLO model weights. If None, uses YOLOv8n.
            confidence: Minimum confidence threshold for detections.
        """
        self.confidence = confidence

        if model_path and Path(model_path).exists():
            logger.info(f"Loading custom model from {model_path}")
            self.model = YOLO(model_path)
        else:
            logger.info("Loading default YOLOv8n model")
            self.model = YOLO("yolov8n.pt")

        logger.info("Anomaly detector initialized")

    def detect(self, image: Image.Image) -> List[DetectionResult]:
        """Detect objects in an image.

        Args:
            image: PIL Image to detect objects in.

        Returns:
            List of DetectionResult objects.
        """
        results = self.model(image, conf=self.confidence, verbose=False)

        detections = []

        if results and len(results) > 0:
            result = results[0]

            if result.boxes is not None:
                boxes = result.boxes.xyxy.cpu().numpy()
                confidences = result.boxes.conf.cpu().numpy()
                class_ids = result.boxes.cls.cpu().numpy().astype(int)

                for box, conf, cls_id in zip(boxes, confidences, class_ids):
                    class_name = (
                        self.ALL_CLASSES[cls_id]
                        if cls_id < len(self.ALL_CLASSES)
                        else f"class_{cls_id}"
                    )

                    is_anomaly = class_name.lower() in [
                        k.lower() for k in self.ANOMALY_CLASSES.keys()
                    ]

                    detections.append(
                        DetectionResult(
                            class_name=class_name,
                            confidence=float(conf),
                            x1=float(box[0]),
                            y1=float(box[1]),
                            x2=float(box[2]),
                            y2=float(box[3]),
                            is_anomaly=is_anomaly,
                        )
                    )

        return detections

    def detect_anomalies_only(self, image: Image.Image) -> List[DetectionResult]:
        """Detect only anomalies in an image.

        Args:
            image: PIL Image to detect objects in.

        Returns:
            List of DetectionResult objects that are flagged as anomalies.
        """
        all_detections = self.detect(image)
        return [d for d in all_detections if d.is_anomaly]

    def get_classes(self) -> List[str]:
        """Get all available detection classes."""
        return self.ALL_CLASSES

    def get_anomaly_classes(self) -> dict:
        """Get anomaly classes with descriptions."""
        return self.ANOMALY_CLASSES
