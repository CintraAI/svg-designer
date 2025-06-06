"""
Image preprocessing module for noise reduction and improved vectorization quality
"""

import cv2
import numpy as np
from typing import Tuple


class ImagePreprocessor:
    """Preprocessor to reduce noise and improve vectorization quality"""
    
    @staticmethod
    def majority_filter(labels: np.ndarray, k: int, window: int) -> np.ndarray:
        """Return new labels after majority vote in window×window neighbourhood."""
        h, w = labels.shape
        win = window
        # pre-allocate array to hold summed counts for each class
        counts = np.zeros((k, h, w), dtype=np.float32)
        for c in range(k):
            mask = (labels == c).astype(np.float32)
            counts[c] = cv2.boxFilter(mask, ddepth=-1, ksize=(win, win), normalize=False, borderType=cv2.BORDER_REPLICATE)
        # argmax along class axis
        new_labels = np.argmax(counts, axis=0).astype(np.int32)
        return new_labels

    @staticmethod
    def majority_colour(img_bgr: np.ndarray, k: int = 10, window: int = 5, passes: int = 2) -> Tuple[np.ndarray, np.ndarray]:
        """Apply k-means color reduction followed by majority filtering to reduce noise"""
        h, w = img_bgr.shape[:2]
        # k-means palette
        data = img_bgr.reshape(-1, 3).astype(np.float32)
        crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 50, 0.2)
        _, labels, centers = cv2.kmeans(data, k, None, crit, 3, cv2.KMEANS_PP_CENTERS)
        labels = labels.reshape(h, w)
        centers = centers.astype(np.uint8)
        # majority filter passes
        for _ in range(passes):
            labels = ImagePreprocessor.majority_filter(labels, k, window)
        # rebuild image
        out = centers[labels]
        return out, centers
    
    @staticmethod
    def preprocess_image(image_data: bytes, k: int = 10, window: int = 5, passes: int = 2) -> bytes:
        """Preprocess image to reduce noise before vectorization"""
        try:
            # Decode image
            nparr = np.frombuffer(image_data, np.uint8)
            img_bgr = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if img_bgr is None:
                raise Exception("Failed to decode image")
            
            # Apply majority color filtering
            clean_bgr, _ = ImagePreprocessor.majority_colour(img_bgr, k=k, window=window, passes=passes)
            
            # Encode back to PNG
            success, encoded_img = cv2.imencode('.png', clean_bgr)
            if not success:
                raise Exception("Failed to encode processed image")
                
            return encoded_img.tobytes()
            
        except Exception as e:
            raise Exception(f"Image preprocessing failed: {str(e)}")