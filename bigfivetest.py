import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Test de personnalité",
    page_icon="🧠",
    layout="centered",
)

TRAITS = [
    "ouverture",
    "conscienciosite",
    "extraversion",
    "agreabilite",
    "ambition",
    "spontaneite",
    "expressivite",
]

TRAIT_LABELS = {
    "ouverture": "Ouverture",
    "conscienciosite": "Conscienciosité",
    "extraversion": "Extraversion",
    "agreabilite": "Agréabilité",
    "ambition": "Ambition",
    "spontaneite": "Spontanéité",
    "expressivite": "Expressivité",
}

TRAIT_DESCRIPTIONS = {
    "ouverture": "Curiosité intellectuelle, idées nouvelles et créativité.",
    "conscienciosite": "Organisation, méthode, régularité et fiabilité.",
    "extraversion": "Sociabilité, dynamisme et énergie dans l'interaction.",
    "agreabilite": "Bienveillance, écoute, coopération et esprit d'équipe.",
    "ambition": "Volonté de progresser, fixer des objectifs élevés et réussir.",
    "spontaneite": "Capacité à improviser, agir sur l'instant et s'adapter sans plan.",
    "expressivite": "Facilité à montrer ses émotions, réactions et points de vue.",
}

QUESTIONS = [
    # --- OUVERTURE ---
    {"text": "J'aime explorer des idées abstraites ou des concepts nouveaux.", "trait": "ouverture", "reverse": False},
    {"text": "Je m'intéresse volontiers à des sujets culturels, artistiques ou théoriques.", "trait": "ouverture", "reverse": False},
    {"text": "Je préfère m'en tenir à des méthodes déjà éprouvées plutôt qu'expérimenter.", "trait": "ouverture", "reverse": True},
    {"text": "Les questions complexes ou inhabituelles piquent ma curiosité.", "trait": "ouverture", "reverse": False},

    # --- CONSCIENCIOSITÉ ---
    {"text": "Je planifie mes tâches et je respecte les échéances fixées.", "trait": "conscienciosite", "reverse": False},
    {"text": "Je vérifie mon travail avec soin pour éviter les oublis ou erreurs.", "trait": "conscienciosite", "reverse": False},
    {"text": "Il m'arrive de remettre à plus tard des choses importantes sans raison.", "trait": "conscienciosite", "reverse": True},
    {"text": "Mon organisation au quotidien est plutôt rigoureuse et régulière.", "trait": "conscienciosite", "reverse": False},

    # --- EXTRAVERSION ---
    {"text": "Je me sens énergisé(e) après avoir passé du temps avec d'autres personnes.", "trait": "extraversion", "reverse": False},
    {"text": "J'engage facilement la conversation avec des personnes que je connais peu.", "trait": "extraversion", "reverse": False},
    {"text": "Je préfère nettement travailler ou réfléchir seul(e) la plupart du temps.", "trait": "extraversion", "reverse": True},
    {"text": "Dans un groupe, je prends volontiers une place active.", "trait": "extraversion", "reverse": False},

    # --- AGRÉABILITÉ ---
    {"text": "Je cherche souvent des compromis pour maintenir de bonnes relations.", "trait": "agreabilite", "reverse": False},
    {"text": "Je perçois facilement ce que ressentent les autres.", "trait": "agreabilite", "reverse": False},
    {"text": "Je réagis souvent de façon critique ou méfiante face aux autres.", "trait": "agreabilite", "reverse": True},
    {"text": "J'aide volontiers lorsqu'un collègue ou un proche rencontre une difficulté.", "trait": "agreabilite", "reverse": False},

    # --- AMBITION ---
    {"text": "Je me fixe des objectifs exigeants pour progresser sur le long terme.", "trait": "ambition", "reverse": False},
    {"text": "Réussir à un haut niveau dans ce que j'entreprends est important pour moi.", "trait": "ambition", "reverse": False},
    {"text": "Je me contente facilement d'un niveau moyen dès que ça fonctionne.", "trait": "ambition", "reverse": True},
    {"text": "Je cherche activement des occasions d'évoluer ou de prendre des responsabilités.", "trait": "ambition", "reverse": False},

    # --- SPONTANÉITÉ ---
    {"text": "J'aime décider sur le coup et saisir des opportunités imprévues.", "trait": "spontaneite", "reverse": False},
    {"text": "Je m'adapte facilement à un changement de programme de dernière minute.", "trait": "spontaneite", "reverse": False},
    {"text": "J'ai besoin que tout soit prévu à l'avance pour me sentir à l'aise.", "trait": "spontaneite", "reverse": True},
    {"text": "Mes réactions sont souvent naturelles et peu calculées.", "trait": "spontaneite", "reverse": False},

    # --- EXPRESSIVITÉ ---
    {"text": "Les autres voient assez facilement ce que je ressens ou ce que je pense.", "trait": "expressivite", "reverse": False},
    {"text": "J'exprime ouvertement mon enthousiasme ou mon désaccord.", "trait": "expressivite", "reverse": False},
    {"text": "Je garde généralement mes émotions et réactions pour moi.", "trait": "expressivite", "reverse": True},
    {"text": "Ma façon de parler ou de réagir est vivante et marquée.", "trait": "expressivite", "reverse": False},
]

LIKERT_OPTIONS = {
    1: "1 - Pas du tout d'accord",
    2: "2 - Plutôt pas d'accord",
    3: "3 - Neutre",
    4: "4 - Plutôt d'accord",
    5: "5 - Tout à fait d'accord",
}


def estimer_mbti_avec_proximite(scores: dict[str, float]) -> dict:
    """Estime un type MBTI à 4 lettres à partir des scores [0, 1] et indique la proximité au seuil 0.50."""
    axes = [
        ("extraversion", "Extraversion", "E", "I"),
        ("ouverture", "Ouverture", "N", "S"),
        ("agreabilite", "Agréabilité", "F", "T"),
        ("conscienciosite", "Conscienciosité", "J", "P"),
    ]

    lettres = []
    details = []

    for cle, nom_trait, lettre_haute, lettre_basse in axes:
        score = scores[cle]
        lettre = lettre_haute if score >= 0.50 else lettre_basse
        ecart = abs(score - 0.50)
        force_pct = int(round((ecart / 0.50) * 100))

        if ecart < 0.08:
            zone = "Proche du seuil (ambigu)"
        elif ecart < 0.20:
            zone = "Modérée"
        else:
            zone = "Marquée"

        lettres.append(lettre)
        details.append({
            "Axe": f"{lettre_haute} / {lettre_basse}",
            "Lettre estimée": lettre,
            "Trait lié": nom_trait,
            "Score": f"{score:.2f}",
            "Écart au seuil (0.50)": f"{ecart:.2f}",
            "Marquage": f"{zone} ({force_pct}%)",
        })

    return {
        "type_mbti": "".join(lettres),
        "details": details,
    }


st.title("🧠 Test de personnalité")
st.markdown("Réponds spontanément à ces questions.")
st.divider()

with st.form("personality_form"):
    responses = {}
    for idx, q in enumerate(QUESTIONS):
        trait_label = TRAIT_LABELS[q["trait"]]
        badge_text = f"{trait_label} (inversé)" if q["reverse"] else trait_label
        badge_color = "orange" if q["reverse"] else "blue"

        st.markdown(f"**{idx + 1}. {q['text']}**")
        #st.badge(badge_text, color=badge_color)

        choice = st.radio(
            label=f"Question {idx + 1}",
            options=list(LIKERT_OPTIONS.keys()),
            format_func=lambda x: LIKERT_OPTIONS[x],
            index=2,
            horizontal=True,
            label_visibility="collapsed",
            key=f"q_{idx}",
        )
        responses[idx] = choice
        st.write("")

    submitted = st.form_submit_button(
        "Afficher les scores",
        type="primary",
        width="stretch",
    )

if submitted:
    raw_by_trait = {t: [] for t in TRAITS}

    for idx, q in enumerate(QUESTIONS):
        val = responses[idx]
        adjusted = (6 - val) if q["reverse"] else val
        raw_by_trait[q["trait"]].append(adjusted)

    scores = {}
    for t in TRAITS:
        mean_score = sum(raw_by_trait[t]) / len(raw_by_trait[t])
        norm_score = (mean_score - 1.0) / 4.0
        scores[t] = round(norm_score, 2)

    st.divider()
    st.subheader("Valeurs estimées")

    for t in TRAITS:
        label = TRAIT_LABELS[t]
        val = scores[t]
        st.markdown(f"**{label} : {val:.2f}** — *{TRAIT_DESCRIPTIONS[t]}*")
        st.progress(val)

    st.divider()
    st.subheader("Estimation du type MBTI")

    mbti_res = estimer_mbti_avec_proximite(scores)
    st.metric(label="Type MBTI estimé", value=mbti_res["type_mbti"])

    df_mbti = pd.DataFrame(mbti_res["details"])
    st.dataframe(df_mbti, width="stretch", hide_index=True)
