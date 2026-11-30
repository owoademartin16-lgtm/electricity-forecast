"""Saved model loading and prediction helpers."""

from __future__ import annotations

from pathlib import Path
import warnings

import joblib
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.exceptions import InconsistentVersionWarning

ROOT = Path(__file__).resolve().parent.parent
MODEL_CANDIDATES = (
    ROOT / "electricity_rf_model.joblib",
    ROOT / "model" / "electricity_rf_model.joblib",
)
MODEL_PATH = next((p for p in MODEL_CANDIDATES if p.exists()), MODEL_CANDIDATES[-1])


@st.cache_resource(show_spinner=False)
def load_model():
    """Load the published joblib artifact and return model plus metadata."""
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model file not found: {MODEL_PATH}")
    if MODEL_PATH.stat().st_size < 1000:
        head = MODEL_PATH.read_text(errors="ignore")
        if head.startswith("version https://git-lfs.github.com/spec/v1"):
            raise FileNotFoundError(
                f"Model is an unresolved Git LFS pointer: {MODEL_PATH}. "
                "Run `git lfs pull` before starting the app."
            )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", InconsistentVersionWarning)
        artifact = joblib.load(MODEL_PATH)

    model = artifact
    preprocessor = None
    feature_names = None
    if isinstance(artifact, dict):
        for key in ("model", "estimator", "pipeline", "clf", "regressor"):
            if key in artifact:
                model = artifact[key]
                break
        preprocessor = artifact.get("preprocessor") or artifact.get("encoder")
        feature_names = artifact.get("feature_names") or artifact.get("columns")

    if feature_names is None:
        feature_names = getattr(model, "feature_names_in_", None)
    feature_names = [str(x) for x in feature_names] if feature_names is not None else []

    return {
        "model": model,
        "preprocessor": preprocessor,
        "feature_names": feature_names,
        "artifact": artifact,
    }


def predict(model_bundle: dict, frame: pd.DataFrame) -> np.ndarray:
    """Run the saved model on an already aligned feature frame."""
    model = model_bundle["model"]
    preprocessor = model_bundle["preprocessor"]
    if preprocessor is not None:
        matrix = preprocessor.transform(frame)
    else:
        matrix = frame[model_bundle["feature_names"]] if model_bundle["feature_names"] else frame
    return np.asarray(model.predict(matrix), dtype=float)


def align(frame: pd.DataFrame, feature_names: list[str]) -> pd.DataFrame:
    """Return only the model columns, in order, filling any gap with zero."""
    aligned = frame.copy()
    for col in feature_names:
        if col not in aligned.columns:
            aligned[col] = 0
    return aligned[feature_names]
