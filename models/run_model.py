
"""Run a trained model on cupid_differences_A_B_5-style tabular data."""

from __future__ import annotations

import argparse
from pathlib import Path

import joblib
import pandas as pd


def predict_compatibility(
	profiles: pd.DataFrame | dict[str, object],
	model_path: Path | str,
) -> tuple[bool, float]:
	"""Return compatibility and the predicted class probability for one pair."""
	if isinstance(profiles, pd.DataFrame):
		if len(profiles) != 1:
			raise ValueError("Expected a dataframe containing exactly one pair of profiles.")
		row = profiles.iloc[0].to_dict()
	else:
		row = profiles

	form_profile = "a_career" in row or "a_ambition" in row

	def value(person: str, field: str, form_field: str | None = None) -> object:
		for suffix in (field, form_field):
			if suffix is not None and f"{person}_{suffix}" in row:
				return row[f"{person}_{suffix}"]
		raise ValueError(f"Missing profile field {person}_{field!s}.")

	def number(person: str, field: str, form_field: str | None = None) -> float:
		raw = value(person, field, form_field)
		if pd.isna(raw):
			raise ValueError(f"Profile field {person}_{field} cannot be missing.")
		number_value = float(raw)
		if pd.isna(number_value):
			raise ValueError(f"Profile field {person}_{field} cannot be missing.")
		return number_value

	education_labels = {
		"Bac ou moins": 1,
		"Bac +1/2": 2,
		"Bac +3": 3,
		"Bac +5": 4,
		"Doctorat": 5,
	}

	def education_code(person: str) -> int:
		raw = value(person, "education")
		if pd.isna(raw):
			raise ValueError(f"Education level for {person} cannot be missing.")
		if isinstance(raw, str):
			if raw not in education_labels:
				raise ValueError(f"Unknown education level: {raw!r}.")
			return education_labels[raw]
		code = float(raw)
		if pd.isna(code) or not code.is_integer():
			raise ValueError(f"Invalid education code for {person}: {raw!r}.")
		code = int(code) + (1 if form_profile else 0)
		if code not in range(1, 6):
			raise ValueError(f"Invalid education code for {person}: {raw!r}.")
		return code

	def category_code(
		raw: object,
		categories: tuple[str, ...],
		aliases: dict[str, str] | None = None,
	) -> int:
		label = str(raw)
		label = (aliases or {}).get(label, label)
		try:
			return categories.index(label) + 1
		except ValueError as error:
			raise ValueError(f"Unknown profile category: {raw!r}.") from error

	def location_code(person: str) -> int:
		raw = value(person, "location")
		if pd.isna(raw):
			raise ValueError(f"Location for {person} cannot be missing.")
		if not isinstance(raw, str):
			code = float(raw)
			if pd.isna(code) or not code.is_integer() or int(code) not in range(3):
				raise ValueError(f"Invalid location code for {person}: {raw!r}.")
			return {0: 3, 1: 2, 2: 1}[int(code)]
		return category_code(
			raw,
			("Rural", "Suburban", "Urban"),
			{"Urbain": "Urban", "Suburbain": "Suburban", "Rural": "Rural"},
		)

	career_aliases = {
		"Ingénierie": "Engineering",
		"Santé": "Healthcare",
		"Technologie": "Tech",
		"Entreprenariat": "Entrepreneurship",
		"Droit": "Law",
		"Arts": "Creative Arts",
	}
	love_language_aliases = {
		"Cadeaux": "Receiving Gifts",
		"Moments": "Quality Time",
		"Services": "Acts of Service",
		"Toucher": "Physical Touch",
		"Affirmation": "Words of Affirmation",
	}
	career_categories = (
		"Creative Arts",
		"Education",
		"Engineering",
		"Entrepreneurship",
		"Finance",
		"Healthcare",
		"Law",
		"Marketing",
		"Science",
		"Tech",
	)
	love_language_categories = (
		"Acts of Service",
		"Physical Touch",
		"Quality Time",
		"Receiving Gifts",
		"Words of Affirmation",
	)

	feature_values: dict[str, object] = {}
	for field, form_field in (
		("age", None),
		("career_ambition", "ambition"),
		("openness", None),
		("extraversion", None),
		("agreeableness", None),
		("conscientiousness", None),
		("spontaneity", None),
		("emotional_expressiveness", "expressiveness"),
	):
		feature_values[f"{field}_absolute_difference"] = abs(
			number("a", field, form_field) - number("b", field, form_field)
		)

	for field, coder in (
		("education", education_code),
		("location", location_code),
	):
		pair = sorted((coder("a"), coder("b")))
		feature_values[f"{field}_pair"] = str(tuple(pair))

	for field, categories, aliases in (
		("career_field", career_categories, career_aliases),
		("love_language", love_language_categories, love_language_aliases),
	):
		pair = sorted(
			category_code(
				value(person, field, "career" if field == "career_field" else None),
				categories,
				aliases,
			)
			for person in ("a", "b")
		)
		feature_values[f"{field}_pair"] = str(tuple(pair))

	profile_features = pd.get_dummies(pd.DataFrame([feature_values]))
	loaded_model = joblib.load(model_path)
	if isinstance(loaded_model, dict):
		model = loaded_model.get("modele")
		feature_names = loaded_model.get("colonnes")
		if feature_names is None and isinstance(loaded_model.get("x_train"), pd.DataFrame):
			feature_names = loaded_model["x_train"].columns
		if model is None:
			raise ValueError(f"Model file {model_path} does not contain a compatible estimator.")
	else:
		model = loaded_model
		feature_names = getattr(model, "feature_names_in_", None)
	if feature_names is not None:
		profile_features = profile_features.reindex(columns=feature_names, fill_value=0)
	prediction = model.predict(profile_features)[0]
	probabilities = model.predict_proba(profile_features)[0]
	prediction_index = list(model.classes_).index(prediction)
	confidence = float(probabilities[prediction_index])
	return bool(prediction), confidence


def load_data(path: Path) -> pd.DataFrame:
	"""Load supported tabular formats while preserving feature column names."""
	suffix = path.suffix.lower()
	if suffix == ".csv":
		return pd.read_csv(path)
	if suffix in {".xlsx", ".xls"}:
		return pd.read_excel(path)
	if suffix == ".parquet":
		return pd.read_parquet(path)
	raise ValueError(f"Unsupported input format {suffix!r}; use CSV, Excel, or Parquet.")


def main() -> None:
	parser = argparse.ArgumentParser(
		description="Run a saved estimator on data matching the training feature format."
	)
	parser.add_argument("--model", required=True, help="Path to a joblib-serialized estimator")
	parser.add_argument("--data", required=True, help="Path to the input data table")
	parser.add_argument("--output", default="predictions.csv", help="Output CSV path")
	parser.add_argument(
		"--target-column", help="Optional target column to remove before prediction"
	)
	args = parser.parse_args()

	model = joblib.load(args.model)
	data = load_data(Path(args.data))
	features = data.drop(columns=[args.target_column]) if args.target_column else data
	predictions = model.predict(features)
	result = pd.DataFrame({"prediction": predictions})

	if hasattr(model, "predict_proba"):
		probabilities = model.predict_proba(features)
		classes = getattr(model, "classes_", range(probabilities.shape[1]))
		for index, label in enumerate(classes):
			result[f"probability_{label}"] = probabilities[:, index]

	result.to_csv(args.output, index=False)
	print(f"Saved {len(result)} predictions to {args.output}")


if __name__ == "__main__":
	main()
