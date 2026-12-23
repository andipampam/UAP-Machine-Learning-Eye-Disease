"""Inference & Grad-CAM: exactly the model input contract in metadata.json."""
from __future__ import annotations

import base64
import gc
import io
import json
import os
import threading
import warnings
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

MODEL_NAMES = {"mobilenetv2": "MobileNetV2", "efficientnetb0": "EfficientNet-B0"}
LABELS = {"cataract": "Katarak", "diabetic_retinopathy": "Retinopati diabetik", "glaucoma": "Glaukoma", "normal": "Normal"}
MAX_IMAGE_BYTES = 10 * 1024 * 1024


def project_root() -> Path:
    here = Path(__file__).resolve().parent
    if os.environ.get("UAP_PROJECT_ROOT"):
        return Path(os.environ["UAP_PROJECT_ROOT"]).expanduser().resolve()
    for candidate in (here, here.parent):
        if (candidate / "models" / "metadata.json").is_file():
            return candidate
    return here.parent


def read_metadata(root: Path) -> dict:
    p = root / "models" / "metadata.json"
    if not p.is_file():
        raise FileNotFoundError("models/metadata.json tidak ditemukan. Letakkan folder web di dalam proyek UAP.")
    data = json.loads(p.read_text(encoding="utf-8"))
    if set(data["class_names"]) != set(LABELS) or len(data["class_names"]) != 4:
        raise ValueError("Urutan/jumlah kelas metadata tidak sesuai proyek ini.")
    if data["image_size"] != [160, 160] or data["input"] != {
        "color": "RGB", "resize": "PIL ImageOps.pad bilinear", "padding": [0, 0, 0], "range": [0, 255]
    }:
        raise ValueError("Kontrak preprocessing metadata tidak cocok dengan notebook UAP.")
    if data["gradcam"] != {"feature_layer": "feature_map", "score_layer": "logits", "target": "predicted_class"}:
        raise ValueError("Konfigurasi Grad-CAM tidak sesuai notebook UAP.")
    if set(data["model_files"]) != set(MODEL_NAMES):
        raise ValueError("Metadata harus memuat kedua model.")
    return data


def prepare_image(raw: bytes, size=(160, 160)) -> Image.Image:
    if not raw or len(raw) > MAX_IMAGE_BYTES:
        raise ValueError("Pilih gambar dengan ukuran maksimal 10 MB.")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(raw)) as image:
                if image.format not in {"JPEG", "PNG", "WEBP"}:
                    raise ValueError("Format gambar harus JPEG, PNG, atau WebP.")
                if image.width * image.height > 25_000_000:
                    raise ValueError("Resolusi gambar terlalu besar (maksimal 25 megapiksel).")
                if getattr(image, "n_frames", 1) != 1:
                    raise ValueError("Gunakan gambar tunggal, bukan animasi.")
                rgb = ImageOps.exif_transpose(image).convert("RGB")
                return ImageOps.pad(rgb, tuple(size), method=Image.Resampling.BILINEAR, color=(0, 0, 0))
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
        raise ValueError("File tidak dapat dibaca sebagai gambar yang valid.") from exc


def image_uri(image: Image.Image) -> str:
    mem = io.BytesIO()
    image.save(mem, format="PNG")
    return "data:image/png;base64," + base64.b64encode(mem.getvalue()).decode("ascii")


def heatmap_overlay(image: Image.Image, heatmap: np.ndarray) -> tuple[Image.Image, bool]:
    h = np.asarray(heatmap, dtype=np.float32)
    if h.ndim != 2 or not np.all(np.isfinite(h)):
        raise RuntimeError("Grad-CAM menghasilkan peta yang tidak valid.")
    maximum = float(h.max())
    if maximum <= 1e-12:
        return image.copy(), False
    h = np.clip(h / maximum, 0, 1)
    h = np.asarray(Image.fromarray(h).resize(image.size, Image.Resampling.BILINEAR))
    # Continuous blue -> cyan -> yellow -> red palette. Only positive attribution.
    anchors = np.array([[35, 56, 170], [26, 176, 190], [248, 219, 71], [222, 48, 45]], dtype=np.float32)
    positions = [0., .33, .66, 1.]
    color = np.stack([np.interp(h, positions, anchors[:, c]) for c in range(3)], axis=-1)
    alpha = (0.56 * h)[..., None]
    base = np.asarray(image, dtype=np.float32)
    return Image.fromarray(np.clip(base * (1 - alpha) + color * alpha, 0, 255).astype(np.uint8)), True


class Predictor:
    """Load the requested model lazily and retain only one at a time for limited RAM."""
    def __init__(self, root: Path, metadata: dict):
        self.root = root
        self.meta = metadata
        self.lock = threading.Lock()
        self.name = None
        self.model = None
        self.grad_model = None

    def _load(self, name):
        import tensorflow as tf
        from tensorflow import keras
        if name == self.name and self.grad_model is not None:
            return tf, self.grad_model
        self.name = self.model = self.grad_model = None
        keras.backend.clear_session()
        gc.collect()
        filename = self.meta["model_files"][name]
        if Path(filename).name != filename:
            raise ValueError("Nama file model tidak valid.")
        path = self.root / "models" / filename
        model = keras.models.load_model(str(path), compile=False)
        expected = (None, *self.meta["image_size"], 3)
        if tuple(model.input_shape) != expected or model.output_shape[-1] != len(self.meta["class_names"]):
            raise RuntimeError(f"Bentuk input/output {name} tidak sesuai metadata.")
        feature = model.get_layer(self.meta["gradcam"]["feature_layer"]).output
        logits = model.get_layer(self.meta["gradcam"]["score_layer"]).output
        grad_model = keras.Model(inputs=model.inputs, outputs=[feature, logits, model.output])
        self.name, self.model, self.grad_model = name, model, grad_model
        return tf, grad_model

    def predict(self, image: Image.Image, names: list[str]) -> list[dict]:
        if not names or any(n not in MODEL_NAMES for n in names):
            raise ValueError("Pilihan model tidak valid.")
        results = []
        with self.lock:
            for name in names:
                tf, grad_model = self._load(name)
                # The saved models already contain their own architecture-specific preprocessing.
                batch = tf.convert_to_tensor(np.asarray(image, dtype=np.float32)[None, ...])
                with tf.GradientTape() as tape:
                    tape.watch(batch)
                    features, logits, probabilities = grad_model([batch], training=False)
                    index = int(tf.argmax(probabilities[0]).numpy())
                    score = logits[0, index]
                gradients = tape.gradient(score, features)
                if gradients is None:
                    raise RuntimeError(f"Grad-CAM tidak terhubung ke feature map {name}.")
                weights = tf.reduce_mean(gradients, axis=(1, 2), keepdims=True)
                heatmap = tf.nn.relu(tf.reduce_sum(weights * features, axis=-1))[0].numpy()
                overlay, nonzero = heatmap_overlay(image, heatmap)
                probs = np.asarray(probabilities[0].numpy(), dtype=float)
                if probs.shape != (4,) or not np.all(np.isfinite(probs)) or np.any(probs < 0.) or not np.isclose(probs.sum(), 1., atol=1e-4):
                    raise RuntimeError(f"Probabilitas keluaran {name} tidak valid.")
                classes = self.meta["class_names"]
                results.append({
                    "model": name, "model_name": MODEL_NAMES[name],
                    "predicted_class": classes[index], "predicted_label": LABELS[classes[index]],
                    "confidence": float(probs[index]),
                    "probabilities": [{"class": c, "label": LABELS[c], "probability": float(p)} for c, p in zip(classes, probs)],
                    "gradcam": image_uri(overlay), "gradcam_nonzero": nonzero,
                })
                # Drop iteration-local references before loading a different model.
                del tf, grad_model, batch, features, logits, probabilities, gradients, weights, heatmap, tape, score
        return results
