"""Load the trained photo classifier (MobileNetV3-Small, Keras), if it exists.

The app falls back to text when the model or TensorFlow is missing.
Train it with: python train_classifier.py   (writes models/classifier.keras)
"""
import io
import json
from pathlib import Path

MODEL = Path(__file__).parent / "models" / "classifier.keras"
WEIGHTS = MODEL.with_name("classifier.weights.h5")  # weights only: loads on older and newer Keras versions
CLASSES = MODEL.with_name("classes.json")
MIN_CONFIDENCE = 0.6
_model = None


def available():
    if not (MODEL.exists() and CLASSES.exists()):
        return False
    try:
        import keras  # noqa: F401
        return True
    except ImportError:
        return False


def _load(n_classes):
    """Rebuild the network in code and load only the weights, so a different Keras version still works."""
    import keras
    if WEIGHTS.exists():
        try:
            from train_classifier import build_model
            model = build_model(n_classes, weights=None)
            model.load_weights(WEIGHTS)
            return model
        except Exception:  # noqa: BLE001 - fall back to the full saved model
            pass
    return keras.models.load_model(MODEL, compile=False)


def predict_all(file):
    """Return {object id: probability} for all classes, or None when unavailable."""
    global _model
    if file is None or not available():
        return None
    import numpy as np
    from PIL import Image, ImageOps
    from train_classifier import SIZE
    classes = json.loads(CLASSES.read_text())
    if _model is None:
        try:
            _model = _load(len(classes))
        except Exception:  # noqa: BLE001 - the app keeps working with text only
            return None
    data = file.getvalue() if hasattr(file, "getvalue") else Path(file).read_bytes()
    # phone photos are often stored sideways with an EXIF "rotate" flag: turn them upright first
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB").resize((SIZE, SIZE), Image.BILINEAR)
    p = _model.predict(np.asarray(im, dtype=np.float32)[None], verbose=0)[0]
    return {c: float(v) for c, v in zip(classes, p)}


def predict(file):
    """Return (object id, confidence), or (None, confidence) when unsure, (None, 0.0) when unavailable."""
    probs = predict_all(file)
    if not probs:
        return None, 0.0
    best = max(probs, key=probs.get)
    return (best, probs[best]) if probs[best] >= MIN_CONFIDENCE else (None, probs[best])
