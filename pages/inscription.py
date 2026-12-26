from pathlib import Path

import pandas as pd
import streamlit as st


def faire_row(a_name,a_age,a_educ,a_envi,a_carriere,a_ambi,a_ouver,a_extra,a_agrea,a_cons,a_chrono,a_sponta,a_express,a_langage):
    #conversion education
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


    #conversion environnement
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

    #conversion langage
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
        "a_love_language": a_langage
    }

    df = pd.DataFrame([row])
    return df

chemin_csv = Path(__file__).resolve().parents[1] / "cupidon" / "profils.csv"

st.title("Love(ia)")
st.subheader("Inscription au fichier des amours")

with st.form("Formulaire"):
    nom = st.text_input("Ton nom")
    age = st.number_input("Ton âge", 0, 200)
    a_education = st.select_slider("Quel est ton niveau d'éducation ?", ["Bac ou moins", "Bac +1/2", "Bac +3", "Bac +5", "Doctorat"])
    a_environnement = st.segmented_control("Dans quel environnement vis-tu ?", ["Centre-ville", "Banlieue", "Rural"])
    a_carriere = st.selectbox("Quel est ton domaine d'activité ?", ["Finance", "Ingénierie", "Santé", "Technologie", "Marketing", "Entreprenariat", "Science", "Droit", "Arts", "Education"])
    a_langage = st.selectbox("Qu'est-ce qui te touche le plus en amour ?", ["Recevoir des cadeaux", "Moments partagés", "Rendre service", "Le toucher", "Les mots d'affirmation"])

    st.divider()
    st.markdown("Pour les prochaines questions, réponds sur une échelle de 0 à 1.")
    a_chronotype = st.slider("Est-tu plutôt du matin ou du soir ? (0 = lève-tôt, 1 = couche-tard)", 0.00, 1.00, 0.00, 0.01)
 


    st.markdown("Les prochaines questions concernent le modèle de personnalité Big Five. Pour plus de précision, renseigne-toi : [Wikipédia](https://fr.wikipedia.org/wiki/Mod%C3%A8le_des_Big_Five_(psychologie))")

    a_ambition = st.slider("A quel point est tu une personne ambitieuse ? (ambition)", 0.00, 1.00, 0.00, 0.01)
    a_ouverture = st.slider("A quel point est tu ouvert.e d'esprit ? (ouverture)", 0.00, 1.00, 0.00, 0.01)
    a_extraversion = st.slider("A quel point est-tu extraverti.e ? (0 = introverti.e, 1 = extraverti.e) (extraversion)", 0.00, 1.00, 0.00, 0.01)
    a_agreabilite = st.slider("A quel point privilégies-tu la coopération plutôt que la compétition ? (0 = compétition, 1 = coopération) (agréabilité)", 0.00, 1.00, 0.00, 0.01)
    a_consciensiosite = st.slider("A quel point est-tu rigoureux.se, organisé.e ? (consciensiosité)", 0.00, 1.00, 0.00, 0.01)
    a_spontaneite = st.slider("A quel point est-tu crazy ? Tu agis sur des coups de tête, sans planification. (spontanéité)", 0.00, 1.00, 0.00, 0.01)
    a_expressivite = st.slider("A quel point montres-tu tes émotions ? (expressivité)", 0.00, 1.00, 0.00, 0.01)

    envoyer = st.form_submit_button("Envoyer mon dossier")

if envoyer:
    profil = faire_row(nom,age,a_education,a_environnement,a_carriere,a_ambition,a_ouverture,a_extraversion,a_agreabilite,a_consciensiosite,a_chronotype,a_spontaneite,a_expressivite,a_langage)
    if chemin_csv.exists() and chemin_csv.stat().st_size > 0:
        profil.to_csv(chemin_csv, mode="a", index=False, header=False)
    else:
        chemin_csv.parent.mkdir(parents=True, exist_ok=True)
        profil.to_csv(chemin_csv, index=False)
    st.success("Ton dossier a été enregistré !")
