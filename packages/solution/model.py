#!/usr/bin/env python3

import time
import numpy as np
import cv2
from dt_computer_vision.camera.types import Pixel

from duckietown_messages.actuators.differential_pwm import DifferentialPWM
from solution.config import CONF_THRESHOLD, STOP_DISTANCE, FORWARD_PWM, DEBUG


class MLModel:
    def __init__(self, backend):
        print(f"Initializing MLModel (backend: {backend.__class__.__name__})")
        self.backend = backend
        self.net_h = backend.net_h
        self.net_w = backend.net_w
        self.in_dtype = backend.in_dtype
        self.conf_threshold = CONF_THRESHOLD
        self.stop_distance_m = STOP_DISTANCE
        self.ground_projector = None

    def _run_detector(self, img_bgr):
        x = self._preprocess(img_bgr)
        t0 = time.perf_counter()
        raw = self.backend.infer(x)
        if DEBUG:
            print(f"inference: {(time.perf_counter() - t0) * 1000:.1f} ms")
        return self._postprocess(raw)

    def _postprocess(self, raw: np.ndarray, iou_thr: float = 0.45) -> np.ndarray:
        """Normalize the raw model output to [N, 6] (x1, y1, x2, y2, score, class_id)."""
        return self._apply_nms(raw, iou_thr)

    def _apply_nms(self, raw: np.ndarray, iou_thr: float = 0.45) -> np.ndarray:
        """
        Apply Non-Maximum Suppression to the raw YOLO anchor output.
        raw: [4+C, anchors] -> transposed to [anchors, 4+C]: cx, cy, w, h, score_class0, ...
        Returns [M, 6] (x1, y1, x2, y2, score, class_id).
        """
        # 1. Trasponi in [anchors, 4+C] ed estrai coordinate e punteggi delle classi
        preds = raw.T
        cx = preds[:, 0]
        cy = preds[:, 1]
        w = preds[:, 2]
        h = preds[:, 3]
        class_scores = preds[:, 4:]

        class_ids = class_scores.argmax(axis=1)
        scores = class_scores[np.arange(len(class_scores)), class_ids]

        # 2. Filtra le ancore sotto la soglia CONF_THRESHOLD
        mask = scores >= CONF_THRESHOLD
        if not np.any(mask):
            return np.zeros((0, 6), np.float32)

        cx = cx[mask]
        cy = cy[mask]
        w = w[mask]
        h = h[mask]
        scores = scores[mask]
        class_ids = class_ids[mask]

        # 3. Converti da formato centro (cx, cy, w, h) a formato angolo alto-sinistra (x1, y1)
        x1 = cx - w / 2.0
        y1 = cy - h / 2.0

        # 4. Esegui NMS con cv2.dnn.NMSBoxes (vuole [x1, y1, w, h])
        boxes = np.stack([x1, y1, w, h], axis=1).tolist()
        indices = cv2.dnn.NMSBoxes(
            boxes, scores.tolist(), CONF_THRESHOLD, iou_thr
        )

        if len(indices) == 0:
            return np.zeros((0, 6), np.float32)

        indices = np.array(indices).flatten()

        # 5. Assembla l'output finale [M, 6]: x1, y1, x2, y2, score, class_id
        kept_x1 = x1[indices]
        kept_y1 = y1[indices]
        kept_x2 = kept_x1 + w[indices]
        kept_y2 = kept_y1 + h[indices]
        kept_scores = scores[indices]
        kept_classes = class_ids[indices]

        return np.stack(
            [kept_x1, kept_y1, kept_x2, kept_y2, kept_scores, kept_classes], axis=1
        ).astype(np.float32)


    def _should_stop(self, detections: np.ndarray):
        stop = False

        for x1, y1, x2, y2, score, _ in detections:
            # 1. Ignora detection con confidenza inferiore a CONF_THRESHOLD
            if score < CONF_THRESHOLD:
                continue

            # 2. Prendi il punto centrale in basso del bounding box (dove tocca terra)
            u = float((x1 + x2) / 2.0)
            v = float(y2)
            pix = Pixel(x=u, y=v)

            # Proietta il pixel nel vettore 3D e poi sul piano del pavimento
            vec = self.ground_projector.camera.pixel2vector(pix)
            ground_point = self.ground_projector.vector2ground(vec)

            if ground_point is None:
                continue

            # Distanza euclidea sul pavimento dal robot (in metri)
            dist = np.hypot(ground_point.x, ground_point.y)

            if dist < STOP_DISTANCE:
                stop = True
                break

        return stop


    def _preprocess(self, img_bgr):
        h, w = img_bgr.shape[:2]

        if h != self.net_h or w != self.net_w:
            raise ValueError(
                f"Image size {h}x{w} does not match ONNX! Expected {self.net_h}x{self.net_w}"
            )

        img = img_bgr[:, :, ::-1].astype(self.in_dtype) / 255.0
        img = np.transpose(img, (2, 0, 1))[None, ...]
        return img

    def set_ground_projector(self, gp):
        self.ground_projector = gp

    def get_wheel_velocities_from_image(self, img: np.ndarray):
        try:
            detections = self._run_detector(img)
        except Exception as e:
            print(f"Inference error: {e}")
            return [DifferentialPWM(left=0.0, right=0.0), None]
        if self._should_stop(detections):
            return [DifferentialPWM(left=0.0, right=0.0), detections]
        else:
            return [DifferentialPWM(left=FORWARD_PWM, right=FORWARD_PWM), detections]
