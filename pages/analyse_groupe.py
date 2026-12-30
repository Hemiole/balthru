from itertools import combinations
from pathlib import Path

import pandas as pd
import streamlit as st

from src.regression import predict_compability_score_with_uncertainty

DEFAULT_COMPATIBILITY_THRESHOLD = 65.0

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

RESULT_BASE_COLUMNS = (
    "Personne A",
    "Personne B",
    "Score de compatibilité",
    "Certitude (dispersion des arbres)",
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


def finalize_results(df: pd.DataFrame, threshold: float) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(
            columns=[*RESULT_BASE_COLUMNS, "Classement", "Compatible"]
        )

    out = df.copy()
    out["Personne A"] = out["Personne A"].astype(str)
    out["Personne B"] = out["Personne B"].astype(str)
    out["Score de compatibilité"] = out["Score de compatibilité"].astype(float)
    out["Certitude (dispersion des arbres)"] = out["Certitude (dispersion des arbres)"].astype(float)

    out["Classement"] = (
        out["Score de compatibilité"]
        .rank(ascending=False, method="min")
        .astype(int)
    )
    out["Compatible"] = out["Score de compatibilité"] > threshold

    ordered_cols = [*RESULT_BASE_COLUMNS, "Classement", "Compatible"]
    return (
        out[ordered_cols]
        .sort_values(
            by=["Classement", "Certitude (dispersion des arbres)", "Personne A", "Personne B"],
            ascending=[True, True, True, True],
        )
        .reset_index(drop=True)
    )


def calculate_all_pairs(
    profiles: pd.DataFrame,
    threshold: float,
    progress_bar: st.delta_generator.DeltaGenerator | None = None,
    status_text: st.delta_generator.DeltaGenerator | None = None,
) -> pd.DataFrame:
    pairs = list(combinations(profiles.to_dict("records"), 2))
    total = len(pairs)
    results = []

    for idx, (profile_a, profile_b) in enumerate(pairs, start=1):
        score, uncertainty = predict_compability_score_with_uncertainty(
            make_pair(profile_a, profile_b)
        )
        results.append(
            {
                "Personne A": profile_a["a_name"],
                "Personne B": profile_b["a_name"],
                "Score de compatibilité": float(score),
                "Certitude (dispersion des arbres)": float(uncertainty),
            }
        )
        if progress_bar is not None:
            progress_bar.progress(idx / total)
        if status_text is not None:
            status_text.text(f"Calcul des paires : {idx} / {total}")

    return finalize_results(pd.DataFrame(results), threshold)


def load_results_csv(uploaded_file) -> pd.DataFrame:
    imported = pd.read_csv(uploaded_file)
    missing = [col for col in RESULT_BASE_COLUMNS if col not in imported.columns]
    if missing:
        raise ValueError(
            "Colonnes manquantes dans le CSV importé : " + ", ".join(missing)
        )
    return imported[list(RESULT_BASE_COLUMNS)].copy()


def infer_people_from_results(results: pd.DataFrame, fallback_profiles: pd.DataFrame) -> list[str]:
    if not results.empty:
        names = pd.Index(results["Personne A"]).append(pd.Index(results["Personne B"])).unique()
        return [str(name) for name in names]
    return fallback_profiles["a_name"].astype(str).tolist()


def compute_group_stats(
    results: pd.DataFrame, num_people: int, threshold: float
) -> dict[str, float | int]:
    total_pairs = len(results)
    compatible_pairs = int((results["Score de compatibilité"] > threshold).sum())
    incompatible_pairs = total_pairs - compatible_pairs
    mean_compatibility = float(results["Score de compatibilité"].mean()) if total_pairs else 0.0

    # Chaque couple compatible compte pour 1 match côté A et 1 match côté B.
    avg_matches_per_person = (2 * compatible_pairs / num_people) if num_people else 0.0
    avg_incompatible_per_person = (2 * incompatible_pairs / num_people) if num_people else 0.0

    return {
        "total_pairs": total_pairs,
        "compatible_pairs": compatible_pairs,
        "incompatible_pairs": incompatible_pairs,
        "mean_compatibility": mean_compatibility,
        "avg_matches_per_person": avg_matches_per_person,
        "avg_incompatible_per_person": avg_incompatible_per_person,
    }


def _build_directed_scores(
    results: pd.DataFrame, people: list[str], threshold: float
) -> pd.DataFrame:
    rows = []
    for _, row in results.iterrows():
        a = row["Personne A"]
        b = row["Personne B"]
        score = float(row["Score de compatibilité"])
        uncertainty = float(row["Certitude (dispersion des arbres)"])
        compatible = score > threshold
        rows.append(
            {
                "Source": a,
                "Cible": b,
                "Score": score,
                "Dispersion": uncertainty,
                "Compatible": compatible,
            }
        )
        rows.append(
            {
                "Source": b,
                "Cible": a,
                "Score": score,
                "Dispersion": uncertainty,
                "Compatible": compatible,
            }
        )

    directed = pd.DataFrame(rows)
    if directed.empty:
        return pd.DataFrame(
            columns=["Source", "Cible", "Score", "Dispersion", "Compatible", "Rang"]
        )

    directed["Rang"] = (
        directed.groupby("Source")["Score"]
        .rank(ascending=False, method="min")
        .astype(int)
    )
    return directed


def compute_individual_stats(
    results: pd.DataFrame, people: list[str], threshold: float
) -> pd.DataFrame:
    directed = _build_directed_scores(results, people, threshold=threshold)

    # Position de chaque individu X dans le classement des autres individus Y (Y -> X).
    rank_in_others = (
        directed.groupby("Cible")["Rang"].mean().to_dict()
        if not directed.empty
        else {}
    )

    records = []
    for person in people:
        sub = directed[directed["Source"] == person]
        if sub.empty:
            records.append(
                {
                    "Individu": person,
                    "Compatibilité moyenne": 0.0,
                    "Meilleur score": 0.0,
                    "Meilleur match": None,
                    "Réciprocité": False,
                    "Compatibles": 0,
                    "Incompatibles": 0,
                    "Position moyenne dans les classements": None,
                    "_best_candidates": [],
                }
            )
            continue

        mean_score = float(sub["Score"].mean())
        best_score = float(sub["Score"].max())
        best_candidates = sub[sub["Score"] == best_score].sort_values(
            by=["Dispersion", "Cible"], ascending=[True, True]
        )
        best_match = str(best_candidates.iloc[0]["Cible"])

        compatible_count = int(sub["Compatible"].sum())
        incompatible_count = int((~sub["Compatible"]).sum())
        avg_rank_in_others = rank_in_others.get(person)

        records.append(
            {
                "Individu": person,
                "Compatibilité moyenne": mean_score,
                "Meilleur score": best_score,
                "Meilleur match": best_match,
                "Compatibles": compatible_count,
                "Incompatibles": incompatible_count,
                "Position moyenne dans les classements": (
                    float(avg_rank_in_others) if avg_rank_in_others is not None else None
                ),
                "_best_candidates": list(best_candidates["Cible"]),
            }
        )

    stats_df = pd.DataFrame(records)
    if stats_df.empty:
        return stats_df

    best_match_lookup = {
        row["Individu"]: set(row["_best_candidates"]) for _, row in stats_df.iterrows()
    }
    stats_df["Réciprocité"] = stats_df.apply(
        lambda r: r["Individu"] in best_match_lookup.get(r["Meilleur match"], set()),
        axis=1,
    )

    stats_df["Rang compatibilité moyenne"] = (
        stats_df["Compatibilité moyenne"]
        .rank(ascending=False, method="min")
        .astype(int)
    )
    stats_df["Rang meilleur score"] = (
        stats_df["Meilleur score"]
        .rank(ascending=False, method="min")
        .astype(int)
    )
    stats_df["Rang compatibles"] = (
        stats_df["Compatibles"]
        .rank(ascending=False, method="min")
        .astype(int)
    )
    stats_df["Rang incompatibles"] = (
        stats_df["Incompatibles"]
        .rank(ascending=False, method="min")
        .astype(int)
    )
    stats_df["Rang position moyenne"] = (
        stats_df["Position moyenne dans les classements"]
        .rank(ascending=True, method="min")
        .astype("Int64")
    )

    ordered_cols = [
        "Individu",
        "Compatibilité moyenne",
        "Rang compatibilité moyenne",
        "Meilleur score",
        "Rang meilleur score",
        "Meilleur match",
        "Réciprocité",
        "Compatibles",
        "Rang compatibles",
        "Incompatibles",
        "Rang incompatibles",
        "Position moyenne dans les classements",
        "Rang position moyenne",
    ]
    return (
        stats_df[ordered_cols]
        .sort_values(by=["Rang compatibilité moyenne", "Individu"])
        .reset_index(drop=True)
    )



def build_person_matches_table(
    results: pd.DataFrame, people: list[str], selected_person: str
) -> pd.DataFrame:
    directed = _build_directed_scores(results, people, threshold=0.0)
    if directed.empty:
        return pd.DataFrame(
            columns=[
                "Autre individu",
                "Score de compatibilité",
                "Classement",
                "Dispersion des arbres",
                "Position de l'individu dans son classement",
            ]
        )

    rank_lookup = {
        (row["Source"], row["Cible"]): int(row["Rang"])
        for _, row in directed.iterrows()
    }

    person_view = directed[directed["Source"] == selected_person].copy()
    person_view = person_view.sort_values(
        by=["Rang", "Dispersion", "Cible"], ascending=[True, True, True]
    )

    rows = []
    for _, row in person_view.iterrows():
        other = row["Cible"]
        rows.append(
            {
                "Autre individu": other,
                "Score de compatibilité": float(row["Score"]),
                "Classement": int(row["Rang"]),
                "Dispersion des arbres": float(row["Dispersion"]),
                "Position de l'individu dans son classement": rank_lookup.get((other, selected_person)),
            }
        )

    return pd.DataFrame(rows).reset_index(drop=True)


chemin_csv = Path(__file__).resolve().parent / "cupidon" / "profils.csv"
st.set_page_config(layout="wide")
st.title("Love(ia)")
st.subheader("Outil d'analyse avancée de groupe par régression")

seuil_compatibilite = st.slider(
    "Seuil de compatibilité",
    min_value=0.0,
    max_value=100.0,
    value=DEFAULT_COMPATIBILITY_THRESHOLD,
    step=0.5,
    help="Un couple est considéré compatible strictement au-dessus de ce seuil.",
)

profils = load_profiles(chemin_csv)
afficher_liste_profils = st.toggle("Afficher le groupe", value=False)
if afficher_liste_profils:
    st.dataframe(profils)

col_action, col_import = st.columns([1, 2])
with col_action:
    declencher = st.button("Analyser le groupe", use_container_width=True)
with col_import:
    uploaded_results = st.file_uploader(
        "Importer des résultats (CSV)",
        type=["csv"],
        help="Permet de recharger un export précédent sans recalculer les paires.",
    )

if uploaded_results is not None:
    file_sig = (uploaded_results.name, uploaded_results.size)
    if st.session_state.get("regression_import_sig") != file_sig:
        try:
            imported_raw = load_results_csv(uploaded_results)
            st.session_state["regression_raw_results"] = imported_raw
            st.session_state["regression_people"] = infer_people_from_results(
                imported_raw, profils
            )
            st.session_state["regression_import_sig"] = file_sig
            st.success(f"Résultats importés depuis {uploaded_results.name}.")
        except ValueError as exc:
            st.error(str(exc))

if declencher:
    if len(profils) < 2:
        st.info("Il faut au moins deux profils pour analyser le groupe.")
        st.session_state.pop("regression_raw_results", None)
    else:
        progress_bar = st.progress(0.0)
        status_text = st.empty()
        with st.spinner("Calcul des scores de compatibilité..."):
            raw_results = calculate_all_pairs(
                profils,
                threshold=seuil_compatibilite,
                progress_bar=progress_bar,
                status_text=status_text,
            )[list(RESULT_BASE_COLUMNS)]
        progress_bar.empty()
        status_text.empty()

        st.session_state["regression_raw_results"] = raw_results
        st.session_state["regression_people"] = profils["a_name"].astype(str).tolist()
        st.session_state.pop("regression_import_sig", None)

if "regression_raw_results" in st.session_state and not st.session_state["regression_raw_results"].empty:
    raw_results = st.session_state["regression_raw_results"]
    people = st.session_state["regression_people"]
    resultats = finalize_results(raw_results, threshold=seuil_compatibilite)

    st.dataframe(resultats, use_container_width=True)

    csv_bytes = resultats.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="Télécharger les résultats (CSV)",
        data=csv_bytes,
        file_name="loveia_resultats_regression.csv",
        mime="text/csv",
    )

    st.caption(
        "La dispersion entre les arbres est un indicateur d'incertitude, pas une "
        "probabilité calibrée. Une dispersion plus faible indique un meilleur accord. "
        f"Seuil de compatibilité : > {seuil_compatibilite:.1f}."
    )

    st.divider()
    st.subheader("Statistiques du groupe")
    group_stats = compute_group_stats(resultats, len(people), threshold=seuil_compatibilite)
    col1, col2, col3 = st.columns(3)
    col1.metric("Couples total", group_stats["total_pairs"])
    col2.metric("Couples compatibles", group_stats["compatible_pairs"])
    col3.metric("Couples incompatibles", group_stats["incompatible_pairs"])

    col4, col5, col6 = st.columns(3)
    col4.metric("Compatibilité moyenne", f"{group_stats['mean_compatibility']:.2f}")
    col5.metric("Matchs moyens / personne", f"{group_stats['avg_matches_per_person']:.2f}")
    col6.metric("Incompatibles moyens / personne", f"{group_stats['avg_incompatible_per_person']:.2f}")

    st.divider()
    st.subheader("Statistiques par individu")
    individual_stats = compute_individual_stats(resultats, people, threshold=seuil_compatibilite)
    st.dataframe(individual_stats, use_container_width=True)

    st.divider()
    st.subheader("Détails par individu")
    selected_person = st.selectbox("Choisir un individu", options=people)
    person_matches = build_person_matches_table(resultats, people, selected_person)
    st.dataframe(person_matches, use_container_width=True)
