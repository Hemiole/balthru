from .run_model import predict_compatibility


def predict(dataframe):
	"""Return (compatibility, confidence) for a one-row profiles dataframe.

	Confidence is the predicted class probability, from 0.0 to 1.0.
	"""
	return predict_compatibility(dataframe, "models/Hist Gradient Boosting.joblib")
