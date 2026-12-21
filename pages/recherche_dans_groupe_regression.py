from itertools import combinations
from pathlib import Path

import pandas as pd
import streamlit as st

from src.regression import predict_compability_score_with_uncertainty


PROFILE_COLUMNS = (
    "a_name",
    "a_age",
    "a_education",
    "a_location",
    "a_career",
    "a_ambition",
    "a_openness",
    "a_extraversion",
    "a_agreeableness",
    "a_conscientiousness",
    "a_chronotype",
    "a_spontaneity",
    "a_expressiveness",
    "a_love_language",
)


def load_profiles(csv_path: Path) -> pd.DataFrame:
    if not csv_path.exists() or csv_path.stat().st_size == 0:
        return pd.DataFrame(columns=PROFILE_COLUMNS)

    profiles = pd.read_csv(csv_path)
    if tuple(profiles.columns) == PROFILE_COLUMNS:
        return profiles
    if "a_name" in profiles.columns:
        raise ValueError(f"Unexpected profile CSV columns in {csv_path}.")
    return pd.read_csv(csv_path, header=None, names=PROFILE_COLUMNS)


def make_pair(profile_a: dict[str, object], profile_b: dict[str, object]) -> pd.DataFrame:
    row = {}
    for column in PROFILE_COLUMNS[1:]:
        field = column[2:]
        row[f"a_{field}"] = profile_a[column]
        row[f"b_{field}"] = profile_b[column]
    return pd.DataFrame([row])


def calculate_all_pairs(profiles: pd.DataFrame) -> pd.DataFrame:
    results = []
    for profile_a, profile_b in combinations(profiles.to_dict("records"), 2):
        score, uncertainty = predict_compability_score_with_uncertainty(
            make_pair(profile_a, profile_b)
        )
        results.append(
            {
                "Personne A": profile_a["a_name"],
                "Personne B": profile_b["a_name"],
                "Score de compatibilité": score,
                "Certitude (dispersion des arbres)": uncertainty,
            }
        )
    return pd.DataFrame(results)


chemin_csv = Path(__file__).resolve().parent / "cupidon" / "profils.csv"

st.title("Love(ia)")
st.subheader("Outil d'analyse de groupe par régression")

profils = load_profiles(chemin_csv)
afficher_liste_profils = st.toggle("Afficher le groupe", value=False)
if afficher_liste_profils:
    st.dataframe(profils)

declencher = st.button("Analyser le groupe")

if declencher:
    if len(profils) < 2:
        st.info("Il faut au moins deux profils pour analyser le groupe.")
    else:
        with st.spinner("Calcul des scores de compatibilité..."):
            resultats = calculate_all_pairs(profils)
        st.dataframe(resultats)
        st.caption(
            "La dispersion entre les arbres est un indicateur d'incertitude, pas une "
            "probabilité calibrée. Une dispersion plus faible indique un meilleur accord."
        )
