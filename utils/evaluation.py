# -*- coding: utf-8 -*-
"""Utility functions for dataset‑level and independent test evaluation.

The functions read the CSV splits that are generated during data preparation
(`dataset_train_split.csv`, `dataset_test_split.csv`, `dataset_val_split.csv`).
They load the pre‑trained Hybrid VGG16‑SVM model via the public helper in
`app.py` and compute realistic metrics – accuracy, precision, recall, F1 and
confusion matrix – on two distinct sets:

* **Dataset evaluation** – a stratified train/test split performed on the
  training manifest.  This is useful to see how the model behaves when it is
  trained on a subset of the data.
* **Independent test evaluation** – the official held‑out test split that the
  original project ships with.  No training happens here; we only run the
  model and report the genuine test performance.

Both results are written as JSON files under the project root `artifacts`
directory so the Flask UI can load them without any additional processing.
"""

import sys
import os
# Add the project root to sys.path so that imports from app.py work when this script is executed from the utils folder.
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

import os
from pathlib import Path
from typing import Dict, Any, Tuple

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
)
from sklearn.model_selection import StratifiedShuffleSplit

# Import the model loader from the main application.  Import is lazy to avoid
# importing heavy TF/Keras at module import time when the UI only needs the
# JSON files.

def _load_hybrid_model():
    from app import load_hybrid_vgg16_svm_model
    return load_hybrid_vgg16_svm_model()


def _load_csv(csv_path: str) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    # The original CSVs contain a column "class_name" representing the label.
    # For backward compatibility we also accept a column named "label".
    if "class_name" in df.columns:
        df = df.rename(columns={"class_name": "label"})
    if "label" not in df.columns or "filepath" not in df.columns:
        raise ValueError(f"CSV {csv_path} must contain 'filepath' and a label column (found columns: {list(df.columns)})")
    return df
    df = pd.read_csv(csv_path)
    # Expected columns: filepath, label (string matching CLASSES)
    if "label" not in df.columns or "filepath" not in df.columns:
        raise ValueError(f"CSV {csv_path} must contain 'filepath' and 'label' columns")
    return df


def _predict(model, filepaths: pd.Series) -> Tuple[np.ndarray, np.ndarray]:
    """Run the model on a list of image paths.

    The model returned by ``load_hybrid_vgg16_svm_model`` follows the same API as
    the original pipeline – it accepts a list of file paths and returns a dict
    with ``predictions`` (class strings) and ``probabilities`` (numpy array).
    """
    # The original code in ``run_comprehensive_audit_and_eval.py`` uses a helper
    # that loads images, extracts VGG16 embeddings and feeds an SVM.  To keep the
    # behaviour identical we reuse that helper directly.
    from app import predict_hybrid_vgg16_svm  # type: ignore

    results = predict_hybrid_vgg16_svm(filepaths.tolist())
    preds = np.array(results["predictions"])
    probs = np.array(results["probabilities"])
    return preds, probs


def _compute_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, Any]:
    precision = precision_score(y_true, y_pred, average="weighted", zero_division=0)
    recall = recall_score(y_true, y_pred, average="weighted", zero_division=0)
    f1 = f1_score(y_true, y_pred, average="weighted", zero_division=0)
    acc = accuracy_score(y_true, y_pred)
    report = classification_report(y_true, y_pred, output_dict=True, zero_division=0)
    cm = confusion_matrix(y_true, y_pred).tolist()

    return {
        "accuracy": round(acc * 100.0, 2),
        "precision": round(precision * 100.0, 2),
        "recall": round(recall * 100.0, 2),
        "f1_score": round(f1 * 100.0, 2),
        "classification_report": report,
        "confusion_matrix": cm,
    }


def evaluate_dataset_split(
    train_csv: str = "dataset/processed/dataset_train_split.csv",
    test_size: float = 0.2,
    random_state: int = 42,
) -> Dict[str, Any]:
    """Perform a stratified split on the *training* manifest and evaluate.

    Returns a dictionary containing the split sizes and the computed metrics.
    """
    df = _load_csv(train_csv)
    X = df["filepath"].values
    y = df["label"].values
    splitter = StratifiedShuffleSplit(
        n_splits=1, test_size=test_size, random_state=random_state
    )
    train_idx, test_idx = next(splitter.split(X, y))
    train_paths, test_paths = X[train_idx], X[test_idx]
    test_labels = y[test_idx]

    model = _load_hybrid_model()
    preds, _ = _predict(model, pd.Series(test_paths))
    metrics = _compute_metrics(test_labels, preds)
    metrics["train_size"] = len(train_paths)
    metrics["test_size"] = len(test_paths)
    return metrics


def evaluate_independent_test(
    test_csv: str = "dataset/processed/dataset_test_split.csv",
) -> Dict[str, Any]:
    """Evaluate the final model on the official held‑out test set.
    No training occurs – we simply load the model and predict.
    """
    df = _load_csv(test_csv)
    paths = df["filepath"].values
    labels = df["label"].values
    model = _load_hybrid_model()
    preds, _ = _predict(model, pd.Series(paths))
    metrics = _compute_metrics(labels, preds)
    metrics["test_size"] = len(paths)
    return metrics


def save_json(data: Dict[str, Any], out_path: str):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def run_all(evaluation_dir: str = "artifacts/evaluation"):
    """Entry point used by the Flask admin page or by the batch script.
    It writes two JSON files:
        * dataset_metrics.json
        * independent_metrics.json
    """
    dataset_metrics = evaluate_dataset_split()
    indep_metrics = evaluate_independent_test()

    save_json(dataset_metrics, os.path.join(evaluation_dir, "dataset_metrics.json"))
    save_json(indep_metrics, os.path.join(evaluation_dir, "independent_metrics.json"))
    print(f"Evaluation results written to {evaluation_dir}")


if __name__ == "__main__":
    run_all()
