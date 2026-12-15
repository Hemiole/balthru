from pathlib import Path

from .run_model import predict_compatibility


MODEL_PATH = Path(__file__).resolve().parent / "Hist Gradient Boostingv2.joblib"


def predict(dataframe):
	"""Return (compatibility, confidence) for a one-row profiles dataframe.

	Confidence is the predicted class probability, from 0.0 to 1.0.
	"""
	return predict_compatibility(dataframe, MODEL_PATH)
