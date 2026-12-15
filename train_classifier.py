"""Train the photo classifier with transfer learning (MobileNetV3-Small, pretrained on ImageNet).

Dataset layout (photos per object, different angles/light/backgrounds):
    dataset/
      door_handle/   publike/*.jpg   vetjake/*.jpg
      cabinet_door/  publike/*.jpg   vetjake/*.jpg
      chair_table/   publike/*.jpg   vetjake/*.jpg
      drawer/        publike/*.jpg   vetjake/*.jpg

Frozen test set: every photo whose file name hashes to 0 (md5 % 5) is a TEST photo and is never
used for training or for choosing the model. The rule depends only on the file name, so a photo
stays in the same split forever, and adding new photos never moves old ones.

Run (laptop CPU is enough, ~2 minutes):
    pip install tensorflow pillow
    python train_classifier.py                 # train + evaluate on the frozen test set
    python train_classifier.py --cv 5          # also 5-fold cross-validation on the training part
    python train_classifier.py --extra-test my_new_photos/   # extra unseen photos, same sub-folders

Only the new last layer is trained (feature extraction): the pretrained layers already know
edges, textures and shapes. Output: models/classifier.keras, models/classes.json, models/report.json
"""
import argparse
import hashlib
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
ROOT = Path(__file__).parent
# "other" = none of our objects (bath, sink, fridge, bed…): lets the model say "this is not one of mine"
CLASSES = ["cabinet_door", "chair_table", "door_handle", "drawer", "other", "railing", "wall_socket"]
SIZE = 224
SEED = 42


def is_test(path):
    """Frozen test split for the public photos. Own photos (vetjake/) are always training data: their test
    photos live in a separate folder (test_vetjake/), split by OBJECT so the same drawer is never on both sides."""
    if "vetjake" in Path(path).parts:
        return False
    return int(hashlib.md5(source_id(path).encode()).hexdigest(), 16) % 5 == 0


def source_id(path):
    """The original photo a file comes from: oi_X.jpg (tight crop) and oi_X_ctx.jpg (the whole photo, with the
    door or wall around the object) are the same photo, so they always land on the same side of every split."""
    return Path(path).stem.removesuffix("_ctx")


def list_photos(data_dir):
    items = []
    for ci, c in enumerate(CLASSES):
        for p in sorted((Path(data_dir) / c).rglob("*")):
            if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
                items.append((p, ci))
    return items


def load_image(path):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")  # phone photos: honour the EXIF rotation
    im = im.resize((SIZE, SIZE), Image.BILINEAR)  # the whole photo, slightly squeezed: no part is cut off
    return np.asarray(im, dtype=np.float32)  # 0..255, MobileNetV3 in Keras rescales inside the model


def load(items):
    if not items:
        return np.zeros((0, SIZE, SIZE, 3), np.float32), np.zeros((0,), np.int64)
    return np.stack([load_image(p) for p, _ in items]), np.array([y for _, y in items])


def build_model(n_classes, weights="imagenet"):
    import keras
    from keras import layers
    base = keras.applications.MobileNetV3Small(input_shape=(SIZE, SIZE, 3), include_top=False,
                                               weights=weights, pooling="avg")
    base.trainable = False  # keep the pretrained features
    inp = keras.Input((SIZE, SIZE, 3))
    x = layers.RandomFlip("horizontal")(inp)
    x = layers.RandomRotation(0.05)(x)
    x = layers.RandomZoom(0.15)(x)
    x = layers.RandomContrast(0.2)(x)
    x = layers.RandomBrightness(0.2, value_range=(0, 255))(x)  # home photos: dim or bright rooms
    x = layers.RandomTranslation(0.1, 0.1)(x)  # the object is not always in the centre
    x = base(x, training=False)
    x = layers.Dropout(0.3)(x)
    out = layers.Dense(n_classes, activation="softmax")(x)
    model = keras.Model(inp, out)
    model.compile(optimizer=keras.optimizers.Adam(1e-3), loss="sparse_categorical_crossentropy",
                  metrics=["accuracy"])
    return model


def fit(x, y, weights, epochs):
    import keras
    keras.utils.set_random_seed(SEED)
    model = build_model(len(CLASSES), weights)
    model.fit(x, y, epochs=epochs, batch_size=16, verbose=0, shuffle=True)
    return model


def evaluate(model, x, y, items=None):
    p = model.predict(x, verbose=0)
    pred = p.argmax(1)
    cm = np.zeros((len(CLASSES), len(CLASSES)), int)
    for t, q in zip(y, pred):
        cm[t, q] += 1
    per_class = {c: (float(cm[i, i] / cm[i].sum()) if cm[i].sum() else None) for i, c in enumerate(CLASSES)}
    rows = []
    if items is not None:
        for (path, t), q, pr in zip(items, pred, p):
            rows.append({"file": str(Path(path).relative_to(ROOT)) if ROOT in Path(path).parents else str(path),
                         "true": CLASSES[t], "pred": CLASSES[q], "confidence": round(float(pr.max()), 3)})
    return {"n": int(len(y)), "accuracy": float((pred == y).mean()) if len(y) else None,
            "per_class": per_class, "confusion_matrix": cm.tolist(), "predictions": rows}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(ROOT / "dataset"))
    ap.add_argument("--epochs", type=int, default=25)
    ap.add_argument("--cv", type=int, default=0, help="k-fold cross-validation on the training part")
    ap.add_argument("--weights", default="imagenet", help="'imagenet' (downloaded once) or a local .h5 file")
    ap.add_argument("--extra-test", default=None, help="folder with extra unseen photos (same class sub-folders)")
    args = ap.parse_args()

    items = list_photos(args.data)
    train_items = [it for it in items if not is_test(it[0])]
    test_items = [it for it in items if is_test(it[0])]
    print(f"photos: {len(items)}  train: {len(train_items)}  frozen test: {len(test_items)}")
    for ci, c in enumerate(CLASSES):
        print(f"  {c:13s} train {sum(1 for _, y in train_items if y == ci):3d}  test {sum(1 for _, y in test_items if y == ci):3d}")
    x_tr, y_tr = load(train_items)
    x_te, y_te = load(test_items)

    report = {"model": "MobileNetV3-Small (ImageNet) frozen + new softmax layer", "epochs": args.epochs,
              "n_train": len(train_items), "n_test": len(test_items)}

    if args.cv:
        # folds by source photo, so a crop and its whole-photo version are never in train and validation at once
        rng = np.random.default_rng(SEED)
        sources = sorted({source_id(p) for p, _ in train_items})
        fold_of = {s: k % args.cv for k, s in enumerate(rng.permutation(sources))}
        item_fold = np.array([fold_of[source_id(p)] for p, _ in train_items])
        order = np.arange(len(y_tr))
        accs = []
        for k in range(args.cv):
            val_idx = order[item_fold == k]
            tr_idx = order[item_fold != k]
            m = fit(x_tr[tr_idx], y_tr[tr_idx], args.weights, args.epochs)
            acc = evaluate(m, x_tr[val_idx], y_tr[val_idx])["accuracy"]
            accs.append(acc)
            print(f"  fold {k + 1}/{args.cv}: {acc:.1%}")
        report["cv"] = {"k": args.cv, "fold_accuracy": accs, "mean": float(np.mean(accs)), "std": float(np.std(accs))}
        print(f"cross-validation: {np.mean(accs):.1%} ± {np.std(accs):.1%}")

    model = fit(x_tr, y_tr, args.weights, args.epochs)
    report["test"] = evaluate(model, x_te, y_te, test_items)
    print(f"FROZEN TEST accuracy (photos the model has never seen): {report['test']['accuracy']:.1%}"
          f"  ({sum(r['true'] == r['pred'] for r in report['test']['predictions'])}/{len(y_te)})")
    for c, a in report["test"]["per_class"].items():
        print(f"  {c:13s} {a:.0%}" if a is not None else f"  {c:13s} -")

    if args.extra_test:
        ex_items = list_photos(args.extra_test)
        x_ex, y_ex = load(ex_items)
        report["extra_test"] = evaluate(model, x_ex, y_ex, ex_items)
        print(f"EXTRA TEST accuracy: {report['extra_test']['accuracy']:.1%} on {len(y_ex)} photos")

    out = ROOT / "models"
    out.mkdir(exist_ok=True)
    model.save(out / "classifier.keras")
    model.save_weights(out / "classifier.weights.h5")  # portable across Keras versions (used by the app)
    (out / "classes.json").write_text(json.dumps(CLASSES))
    (out / "report.json").write_text(json.dumps(report, indent=1))
    print("saved models/classifier.keras and models/report.json")


if __name__ == "__main__":
    main()
