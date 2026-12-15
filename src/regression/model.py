from __future__ import annotations

import json
import numbers
from functools import lru_cache
from pathlib import Path
from statistics import pstdev

import joblib
import pandas as pd


ROOT_PATH = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT_PATH / "models" / "compatibility_score_regressor.joblib"
MAPPING_PATH = Path(__file__).resolve().parents[1] / "classification" / "mapping.json"

_NUMERIC_FIELDS = (
    ("age", None),
    ("career_ambition", "ambition"),
    ("openness", None),
    ("extraversion", None),
    ("agreeableness", None),
    ("conscientiousness", None),
    ("spontaneity", None),
    ("emotional_expressiveness", "expressiveness"),
)

_CAREER_ALIASES = {
    "Ingénierie": "Engineering",
    "Santé": "Healthcare",
    "Technologie": "Tech",
    "Entreprenariat": "Entrepreneurship",
    "Droit": "Law",
    "Arts": "Creative Arts",
}
_LOVE_LANGUAGE_ALIASES = {
    "Cadeaux": "Receiving Gifts",
    "Moments": "Quality Time",
    "Services": "Acts of Service",
    "Toucher": "Physical Touch",
    "Affirmation": "Words of Affirmation",
    "Recevoir des cadeaux": "Receiving Gifts",
    "Moments partagés": "Quality Time",
    "Rendre service": "Acts of Service",
    "Le toucher": "Physical Touch",
    "Les mots d'affirmation": "Words of Affirmation",
}


def _load_mapping() -> dict[str, dict[str, str]]:
    with MAPPING_PATH.open("r", encoding="utf-8") as mapping_file:
        return json.load(mapping_file)


def _profile_value(
    row: dict[str, object], person: str, field: str, form_field: str | None = None
) -> object:
    for suffix in (field, form_field):
        if suffix is not None and f"{person}_{suffix}" in row:
            return row[f"{person}_{suffix}"]
    raise ValueError(f"Missing profile field {person}_{field}.")


def _number(
    row: dict[str, object], person: str, field: str, form_field: str | None = None
) -> float:
    raw = _profile_value(row, person, field, form_field)
    if pd.isna(raw):
        raise ValueError(f"Profile field {person}_{field} cannot be missing.")
    value = float(raw)
    if pd.isna(value):
        raise ValueError(f"Profile field {person}_{field} cannot be missing.")
    return value


def _category_code(
    field: str,
    raw: object,
    mapping: dict[str, dict[str, str]],
    aliases: dict[str, str] | None = None,
) -> int:
    if isinstance(raw, numbers.Real) and not isinstance(raw, bool):
        code = float(raw)
        if pd.isna(code) or not code.is_integer():
            raise ValueError(f"Invalid {field} code: {raw!r}.")
        code = int(code)
        if str(code) not in mapping[field]:
            raise ValueError(f"Invalid {field} code: {raw!r}.")
        return code

    label = (aliases or {}).get(str(raw).strip(), str(raw).strip())
    for code, mapped_label in mapping[field].items():
        if label == mapped_label:
            return int(code)
    raise ValueError(f"Unknown {field}: {raw!r}.")


def _education_code(
    row: dict[str, object], person: str, mapping: dict[str, dict[str, str]], form_profile: bool
) -> int:
    raw = _profile_value(row, person, "education")
    if pd.isna(raw):
        raise ValueError(f"Education level for {person} cannot be missing.")
    if isinstance(raw, str):
        aliases = {
            "Bac ou moins": "Baccalauréat",
            "Bac +1/2": "BTS/DUT",
            "Bac +3": "Licence",
            "Bac +5": "Master",
            "Baccalaureat": "Baccalauréat",
            "BTS": "BTS/DUT",
            "DUT": "BTS/DUT",
        }
        label = aliases.get(raw.strip(), raw.strip())
        for code, mapped_label in mapping["education"].items():
            if label == mapped_label:
                return int(code)
        raise ValueError(f"Unknown education level: {raw!r}.")

    code = float(raw)
    if pd.isna(code) or not code.is_integer():
        raise ValueError(f"Invalid education code for {person}: {raw!r}.")
    code = int(code)
    if form_profile and code in range(0, 5):
        code += 1
    if str(code) not in mapping["education"]:
        raise ValueError(f"Invalid education code for {person}: {raw!r}.")
    return code


def _location_code(
    row: dict[str, object], person: str, mapping: dict[str, dict[str, str]], form_profile: bool
) -> int:
    raw = _profile_value(row, person, "location")
    if pd.isna(raw):
        raise ValueError(f"Location for {person} cannot be missing.")
    if not isinstance(raw, str):
        code = float(raw)
        if pd.isna(code) or not code.is_integer():
            raise ValueError(f"Invalid location code for {person}: {raw!r}.")
        code = int(code)
        if form_profile and code in range(0, 3):
            code = {0: 3, 1: 2, 2: 1}[code]
        if str(code) not in mapping["location"]:
            raise ValueError(f"Invalid location code for {person}: {raw!r}.")
        return code
    return _category_code(
        "location",
        raw,
        mapping,
        {
            "Urbain": "Urban",
            "Centre-ville": "Urban",
            "Suburbain": "Suburban",
            "Banlieue": "Suburban",
        },
    )


def _feature_row(
    row: dict[str, object], mapping: dict[str, dict[str, str]]
) -> dict[str, object]:
    form_profile = "a_career" in row or "a_ambition" in row
    features: dict[str, object] = {}

    for field, form_field in _NUMERIC_FIELDS:
        features[f"{field}_absolute_difference"] = abs(
            _number(row, "a", field, form_field) - _number(row, "b", field, form_field)
        )

    coded_pairs = {
        "education": lambda person: _education_code(row, person, mapping, form_profile),
        "location": lambda person: _location_code(row, person, mapping, form_profile),
        "career_field": lambda person: _category_code(
            "career_field",
            _profile_value(row, person, "career_field", "career"),
            mapping,
            _CAREER_ALIASES,
        ),
        "love_language": lambda person: _category_code(
            "love_language",
            _profile_value(row, person, "love_language"),
            mapping,
            _LOVE_LANGUAGE_ALIASES,
        ),
    }
    for field, code_for in coded_pairs.items():
        features[f"{field}_pair"] = str(tuple(code_for(person) for person in ("a", "b")))

    return features


def build_features(
    profiles: pd.DataFrame | dict[str, object],
    mapping: dict[str, dict[str, str]] | None = None,
) -> pd.DataFrame:
    """Convert one pair or a table of pairs to the model's training features."""
    if isinstance(profiles, pd.DataFrame):
        rows = profiles.to_dict(orient="records")
    else:
        rows = [profiles]
    if not rows:
        raise ValueError("Expected at least one pair of profiles.")
    selected_mapping = mapping if mapping is not None else _load_mapping()
    return pd.get_dummies(pd.DataFrame([_feature_row(row, selected_mapping) for row in rows]))


@lru_cache(maxsize=4)
def _load_model(model_path: str) -> object:
    return joblib.load(model_path)


def predict_compability_score(
    profiles: pd.DataFrame | dict[str, object],
    model_path: Path | str = MODEL_PATH,
) -> float:
    """Predict a couple's numeric compatibility score from one profile pair."""
    model, features = _model_and_features(profiles, model_path)
    return float(model.predict(features)[0])


def predict_compability_score_with_uncertainty(
    profiles: pd.DataFrame | dict[str, object],
    model_path: Path | str = MODEL_PATH,
) -> tuple[float, float]:
    """Return the score and standard deviation of the forest's tree predictions."""
    model, features = _model_and_features(profiles, model_path)
    estimators = getattr(model, "estimators_", None)
    if estimators is None or len(estimators) == 0:
        raise ValueError("The loaded regressor does not expose individual tree predictions.")

    feature_values = features.to_numpy()
    tree_predictions = [
        float(estimator.predict(feature_values)[0]) for estimator in estimators
    ]
    return float(model.predict(features)[0]), pstdev(tree_predictions)


def _model_and_features(
    profiles: pd.DataFrame | dict[str, object],
    model_path: Path | str,
) -> tuple[object, pd.DataFrame]:
    if isinstance(profiles, pd.DataFrame) and len(profiles) != 1:
        raise ValueError("Expected a dataframe containing exactly one pair of profiles.")

    features = build_features(profiles)
    loaded_model = _load_model(str(Path(model_path).resolve()))
    if isinstance(loaded_model, dict):
        model = loaded_model.get("modele")
        feature_names = loaded_model.get("colonnes")
        if model is None:
            raise ValueError(f"Model file {model_path} does not contain a compatible estimator.")
    else:
        model = loaded_model
        feature_names = getattr(model, "feature_names_in_", None)

    if model is None:
        raise ValueError(f"Model file {model_path} does not contain a compatible estimator.")
    if feature_names is not None:
        features = features.reindex(columns=feature_names, fill_value=0)
    return model, features
