# Love(i,a) 
Projet de Machine Learning visant à estimer la compatibilité amoureuse entre deux personnes (A et B) à partir de leurs profils (personnalité, mode de vie, communication, carrière et informations personnelles), afin d'identifier les associations les plus prometteuses au sein d'un groupe.

## Données utilisées
- **Source :** Dataset *Cupid's Algorithm* https://www.kaggle.com/datasets/likithagedipudi/cupids-algorithm
- **Variables principales :**
  - *Personnalité :* ouverture d'esprit, extraversion, agréabilité, conscience professionnelle
  - *Carrière :* domaine professionnel, ambition
  - *Mode de vie :* chronotype, spontanéité
  - *Communication :* expressivité émotionnelle, langage de l'amour
  - *Infos personnelles :* âge, niveau d'études, lieu de résidence

## Stack technique
- **Langage :** Python
- **Bibliothèques :** pandas, scikit-learn, joblib, streamlit

## Répartition du travail
Projet réalisé en équipe de 3 :
- **Iris :** Recherche et développement du modèle de Machine Learning (entraînement, évaluation et sauvegarde du modèle de classification).
- **Yaline :** Réaménagement, nettoyage et traitement des données pour les rendre exploitables.
- **Antonin :** Développement du support d'utilisation (interface web / application et connexion avec le modèle entraîné pour transmettre les données et obtenir la compatibilité).
