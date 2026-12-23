from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Love(ia) - Inscription",
    page_icon="💘",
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

SLIDER_KEYS = {
    "ambition": "slider_ambition",
    "ouverture": "slider_ouverture",
    "extraversion": "slider_extraversion",
    "agreabilite": "slider_agreabilite",
    "conscienciosite": "slider_conscienciosite",
    "spontaneite": "slider_spontaneite",
    "expressivite": "slider_expressivite",
}

for trait_name, slider_key in SLIDER_KEYS.items():
    if slider_key not in st.session_state:
        st.session_state[slider_key] = 0.00


def calculer_scores_questionnaire(reponses_dict: dict[int, int]) -> dict[str, float]:
    """Calcule les scores normalisés entre 0.00 et 1.00 pour chaque trait."""
    raw_by_trait = {t: [] for t in TRAITS}
    for idx, q in enumerate(QUESTIONS):
        val = reponses_dict[idx]
        adjusted = (6 - val) if q["reverse"] else val
        raw_by_trait[q["trait"]].append(adjusted)

    scores = {}
    for t in TRAITS:
        mean_score = sum(raw_by_trait[t]) / len(raw_by_trait[t])
        norm_score = (mean_score - 1.0) / 4.0
        scores[t] = round(norm_score, 2)
    return scores


def faire_row(
    a_name,
    a_age,
    a_educ,
    a_envi,
    a_carriere,
    a_ambi,
    a_ouver,
    a_extra,
    a_agrea,
    a_cons,
    a_chrono,
    a_sponta,
    a_express,
    a_langage,
):
    match a_educ:
        case "Bac ou moins":
            a_educ = 0
        case "Bac +1/2":
            a_educ = 1
        case "Bac +3":
            a_educ = 2
        case "Bac +5":
            a_educ = 3
        case "Doctorat":
            a_educ = 4

    match a_envi:
        case "Centre-ville":
            a_envi = 0
        case "Banlieue":
            a_envi = 1
        case "Rural":
            a_envi = 2

    match a_carriere:
        case "Finance":
            a_carriere = "Finance"
        case "Ingénierie":
            a_carriere = "Engineering"
        case "Santé":
            a_carriere = "Healthcare"
        case "Technologie":
            a_carriere = "Tech"
        case "Marketing":
            a_carriere = "Marketing"
        case "Entreprenariat":
            a_carriere = "Entrepreneurship"
        case "Science":
            a_carriere = "Science"
        case "Droit":
            a_carriere = "Law"
        case "Arts":
            a_carriere = "Arts"
        case "Education":
            a_carriere = "Education"

    match a_langage:
        case "Recevoir des cadeaux":
            a_langage = "Receiving Gifts"
        case "Moments partagés":
            a_langage = "Quality Time"
        case "Rendre service":
            a_langage = "Acts of Service"
        case "Le toucher":
            a_langage = "Physical Touch"
        case "Les mots d'affirmation":
            a_langage = "Words of Affirmation"

    row = {
        "a_name": a_name,
        "a_age": a_age,
        "a_education": a_educ,
        "a_location": a_envi,
        "a_career": a_carriere,
        "a_ambition": a_ambi,
        "a_openness": a_ouver,
        "a_extraversion": a_extra,
        "a_agreeableness": a_agrea,
        "a_conscientiousness": a_cons,
        "a_chronotype": a_chrono,
        "a_spontaneity": a_sponta,
        "a_expressiveness": a_express,
        "a_love_language": a_langage,
    }

    return pd.DataFrame([row])


chemin_csv = Path(__file__).resolve().parent / "cupidon" / "profils.csv"

st.title("Love(ia)")
st.subheader("Inscription au fichier des amours")

st.markdown("Réponds au test de personnalité et au questionnaire pour qu'on puisse trouver ton âme soeur !")

# --- MINI-TEST GUIDÉ (HORS st.form POUR METTRE À JOUR LES SLIDERS EN DIRECT) ---
with st.expander("Test de personnalité", expanded=True):
    #st.caption(
    #    "Réponds à ce test pour plus de précision sur ta personnalité."
    #)
    quiz_responses = {}
    for idx, q in enumerate(QUESTIONS):
        trait_label = TRAIT_LABELS[q["trait"]]
        badge_text = f"{trait_label} (inversé)" if q["reverse"] else trait_label
        badge_color = "orange" if q["reverse"] else "blue"

        st.markdown(f"**{idx + 1}. {q['text']}**")
        #st.badge(badge_text, color=badge_color)

        quiz_responses[idx] = st.radio(
            label=f"Question {idx + 1}",
            options=list(LIKERT_OPTIONS.keys()),
            format_func=lambda x: LIKERT_OPTIONS[x],
            index=2,
            #horizontal=True,
            label_visibility="collapsed",
            key=f"quiz_q_{idx}",
        )
        st.write("")
    st.markdown("N'oublie pas d'appliquer les scores au formulaire !")  
    if st.button("Appliquer ces scores au formulaire", type="secondary", width="stretch"):
        scores_estimes = calculer_scores_questionnaire(quiz_responses)
        for trait_name, slider_key in SLIDER_KEYS.items():
            st.session_state[slider_key] = float(scores_estimes[trait_name])
        st.success("Résultats appliquées.")
    

# --- FORMULAIRE PRINCIPAL ---
with st.form("Formulaire"):
    nom = st.text_input("Prénom et nom")
    age = st.number_input("Ton âge", 0, 200, 18)
    a_education = st.select_slider(
        "Quel est ton niveau d'éducation ?",
        ["Bac ou moins", "Bac +1/2", "Bac +3", "Bac +5", "Doctorat"],
    )
    a_environnement = st.segmented_control(
        "Dans quel environnement vis-tu ?",
        ["Centre-ville", "Banlieue", "Rural"],
    )
    a_carriere = st.selectbox(
        "Quel est ton domaine d'activité ?",
        [
            "Finance",
            "Ingénierie",
            "Santé",
            "Technologie",
            "Marketing",
            "Entreprenariat",
            "Science",
            "Droit",
            "Arts",
            "Education",
        ],
    )
    a_langage = st.selectbox(
        "Qu'est-ce qui te touche le plus en amour ?",
        [
            "Recevoir des cadeaux",
            "Moments partagés",
            "Rendre service",
            "Le toucher",
            "Les mots d'affirmation",
        ],
    )

    st.divider()
    st.markdown("Pour les prochaines questions, réponds sur une échelle de 0 à 1.")
    a_chronotype = st.slider(
        "Est-tu plutôt du matin ou du soir ? (0 = lève-tôt, 1 = couche-tard)",
        0.00,
        1.00,
        0.00,
        0.01,
    )

    with st.expander("Ajuster manuellement les traits de personnalité"):
        st.markdown(
            "Les prochaines questions concernent le modèle de personnalité Big Five. "
            "Les valeurs sont calculées automatiquement grâce au test de personnalité, mais tu peux les ajuster."
        )

        a_ambition = st.slider(
            "A quel point est tu une personne ambitieuse ? (ambition)",
            0.00,
            1.00,
            step=0.01,
            key=SLIDER_KEYS["ambition"],
        )
        a_ouverture = st.slider(
            "A quel point est tu ouvert.e d'esprit ? (ouverture)",
            0.00,
            1.00,
            step=0.01,
            key=SLIDER_KEYS["ouverture"],
        )
        a_extraversion = st.slider(
            "A quel point est-tu extraverti.e ? (0 = introverti.e, 1 = extraverti.e) (extraversion)",
            0.00,
            1.00,
            step=0.01,
            key=SLIDER_KEYS["extraversion"],
        )
        a_agreabilite = st.slider(
            "A quel point privilégies-tu la coopération plutôt que la compétition ? (0 = compétition, 1 = coopération) (agréabilité)",
            0.00,
            1.00,
            step=0.01,
            key=SLIDER_KEYS["agreabilite"],
        )
        a_consciensiosite = st.slider(
            "A quel point est-tu rigoureux.se, organisé.e ? (consciensiosité)",
            0.00,
            1.00,
            step=0.01,
            key=SLIDER_KEYS["conscienciosite"],
        )
        a_spontaneite = st.slider(
            "A quel point est-tu crazy ? Tu agis sur des coups de tête, sans planification. (spontanéité)",
            0.00,
            1.00,
            step=0.01,
            key=SLIDER_KEYS["spontaneite"],
        )
        a_expressivite = st.slider(
            "A quel point montres-tu tes émotions ? (expressivité)",
            0.00,
            1.00,
            step=0.01,
            key=SLIDER_KEYS["expressivite"],
        )

    envoyer = st.form_submit_button("Envoyer mon dossier", width="stretch", type="primary")

if envoyer:
    if a_ambition == 0.00 and a_ouverture == 0.00 and a_extraversion == 0.00 and a_agreabilite == 0.00 and a_consciensiosite == 0.00 and a_spontaneite == 0.00 and a_expressivite == 0.00:
        #si tout est a zéro c'est surement que l'utilisateur a oublié d'appuyer sur le bouton du questionnaire
        #on le fait pour lui
        scores_estimes = calculer_scores_questionnaire(quiz_responses)
        a_ambition = float(scores_estimes["ambition"])
        a_ouverture = float(scores_estimes["ouverture"])
        a_extraversion = float(scores_estimes["extraversion"])
        a_agreabilite = float(scores_estimes["agreabilite"])
        a_consciensiosite = float(scores_estimes["conscienciosite"])
        a_spontaneite = float(scores_estimes["spontaneite"])
        a_expressivite = float(scores_estimes["expressivite"])

        st.info("Réponses du test de personnalité appliquées automatiquement.")
    profil = faire_row(nom, age, a_education, a_environnement, a_carriere, a_ambition, a_ouverture, a_extraversion, a_agreabilite, a_consciensiosite, a_chronotype, a_spontaneite, a_expressivite, a_langage)
    if chemin_csv.exists() and chemin_csv.stat().st_size > 0:
        profil.to_csv(chemin_csv, mode="a", index=False, header=False)
    else:
        chemin_csv.parent.mkdir(parents=True, exist_ok=True)
        profil.to_csv(chemin_csv, index=False)
    st.success("Ton dossier a été enregistré !")