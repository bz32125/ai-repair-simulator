"""Grad-CAM: show where the photo model looked when it chose an object.

How it works (Selvaraju et al., 2017):
1. The last convolution layer of MobileNetV3 gives 576 feature maps of 7x7 cells.
2. We ask: how much does the chosen class score change when each feature map changes?
   That is the gradient of the score with respect to the maps.
3. The average gradient of each map is its importance weight.
4. Weighted sum of the maps -> one 7x7 map. Negative values are cut to 0 (ReLU).
5. The 7x7 map is stretched to the photo size and drawn over it: red = looked here.
"""
import io

import numpy as np
from PIL import Image, ImageOps

LAST_CONV = "activation_17"  # last activation before global average pooling


def _parts(model):
    """Split the classifier into: base up to the last conv maps, and the head (pooling + dense)."""
    import keras
    base = next(l for l in model.layers if l.name.startswith("MobileNet"))
    features = keras.Model(base.inputs, base.get_layer(LAST_CONV).output)
    dense = model.layers[-1]
    return features, dense


def heatmap(model, img224: np.ndarray, class_index: int) -> np.ndarray:
    """Return a 7x7 map in [0, 1] for one class. img224: float32 array (224, 224, 3), values 0-255."""
    import tensorflow as tf
    features, dense = _parts(model)
    x = tf.convert_to_tensor(img224[None])
    with tf.GradientTape() as tape:
        maps = features(x, training=False)              # (1, 7, 7, 576)
        tape.watch(maps)
        pooled = tf.reduce_mean(maps, axis=(1, 2))      # global average pooling
        score = dense(pooled)[:, class_index]           # probability of the class
    grads = tape.gradient(score, maps)[0]               # (7, 7, 576)
    weights = tf.reduce_mean(grads, axis=(0, 1))        # importance of each feature map
    cam = tf.nn.relu(tf.reduce_sum(maps[0] * weights, axis=-1)).numpy()
    return cam / cam.max() if cam.max() > 0 else cam


def overlay(photo_bytes: bytes, cam: np.ndarray, alpha: float = 0.55) -> bytes:
    """Draw the map over the photo (red = strong, transparent = weak) and return PNG bytes."""
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(photo_bytes))).convert("RGB")
    im.thumbnail((480, 480))
    big = np.asarray(Image.fromarray(np.uint8(cam * 255)).resize(im.size, Image.BICUBIC), dtype=np.float32) / 255
    color = np.zeros((*big.shape, 3), dtype=np.float32)
    color[..., 0] = 255                                  # red
    color[..., 1] = 160 * (1 - big)                      # orange where weaker
    a = (alpha * big)[..., None]
    out = np.asarray(im, dtype=np.float32) * (1 - a) + color * a
    buf = io.BytesIO()
    Image.fromarray(np.uint8(out)).save(buf, format="PNG")
    return buf.getvalue()


def explain_photo(photo_bytes: bytes, class_id: str):
    """PNG with the Grad-CAM map for class_id, or None if the model is missing."""
    import json
    import photo_classifier as pc
    if not pc.available():
        return None
    from train_classifier import SIZE
    classes = json.loads(pc.CLASSES.read_text())
    if class_id not in classes:
        return None
    if pc._model is None:
        pc._model = pc._load(len(classes))
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(photo_bytes))).convert("RGB").resize((SIZE, SIZE), Image.BILINEAR)
    cam = heatmap(pc._model, np.asarray(im, dtype=np.float32), classes.index(class_id))
    return overlay(photo_bytes, cam)
