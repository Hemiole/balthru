from sklearn.model_selection import train_test_split
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.metrics import (accuracy_score,classification_report,confusion_matrix,roc_auc_score)
from train_test import (train_arbre_aleatoire,train_GBM,train_HGBC)

# données brutes
"""data = pd.read_csv('../../data/cupid_algorithm_dataset.csv',)
y = data["compatible"]
x = data.drop(columns=[
        "compatible",
        "age_difference",
        "relationship_longevity_months",
        "pair_id",])
x = pd.get_dummies(x)
x_train, x_test, y_train, y_test  = train_test_split(x, y, test_size=0.25, random_state=42)"""

# données différences (1 pareille 0, diffréents)
"""data = pd.read_csv('../../differences/cupid_differences_A_B.csv',)
y = data["compatible"]
x = data.drop(columns=[
        "compatible",
        "education_difference",
        "career_ambition_difference",
        "openness_difference",
        "extraversion_difference",
        "agreeableness_difference",
        "conscientiousness_difference",
        "chronotype_difference",
        "spontaneity_difference",
        "emotional_expressiveness_difference",])
x = pd.get_dummies(x)
x_train, x_test, y_train, y_test  = train_test_split(x, y, test_size=0.25, random_state=42)"""

# données différences tuples brute 
"""data = pd.read_csv('../../differences/cupid_differences_A_B_4.csv',)
y = data["compatible"]
x = data.drop(columns=["compatible","pair_id",])
x = pd.get_dummies(x)
x_train, x_test, y_train, y_test  = train_test_split(x, y, test_size=0.25, random_state=42)"""

# données différences tuples rangé 
"""data = pd.read_csv('../../differences/cupid_differences_A_B_5.csv',)
y = data["compatible"]
x = data.drop(columns=["compatible","pair_id",])
x = pd.get_dummies(x)
x_train, x_test, y_train, y_test  = train_test_split(x, y, test_size=0.25, random_state=42)"""

# données + moyenne   
data = pd.read_csv('../../differences/cupid_tuples_A_B_8.csv',)
y = data["compatible"]
x = data.drop(columns=["compatible","pair_id",])
x = pd.get_dummies(x)
x_train, x_test, y_train, y_test  = train_test_split(x, y, test_size=0.25, random_state=42)

# ===========================================================================================================================
def evaluer_modele(modele, nom_modele, x_train, y_train, x_test, y_test):
    """Évalue un modèle de classification et affiche l'importance des variables."""
    print(f"\n{'=' * 50}")
    print(f"ÉVALUATION : {nom_modele}")
    print(f"{'=' * 50}")

    # 1. Prédictions et probabilités
    y_pred_train = modele.predict(x_train)
    y_pred_test = modele.predict(x_test)
    y_proba_test = modele.predict_proba(x_test)[:, 1]

    # 2. Calcul des métriques
    acc_train = accuracy_score(y_train, y_pred_train) * 100
    acc_test = accuracy_score(y_test, y_pred_test) * 100
    auc_test = roc_auc_score(y_test, y_proba_test)

    print(f"Bien classés (Train) : {acc_train:.3f} %")
    print(f"Bien classés (Test)  : {acc_test:.3f} %")
    print(f"Score ROC-AUC (Test) : {auc_test:.3f}")

    # 3. Matrice de confusion et rapport détaillé
    print("\nMatrice de confusion :")
    print(confusion_matrix(y_test, y_pred_test))

    print("\nRapport de classification :")
    print(classification_report(y_test, y_pred_test))

    # 4. Importance des variables (compatible RF, GBM et HGBC)
    if hasattr(modele, "feature_importances_"):
        scores_imp = modele.feature_importances_
    else:
        perm = permutation_importance(
            modele, x_test, y_test, n_repeats=5, random_state=42, n_jobs=-1
        )
        scores_imp = perm.importances_mean

    importances = pd.DataFrame(
        scores_imp, index=x_train.columns, columns=["importance"]
    ).sort_values("importance", ascending=False)

    print("Top 10 des variables les plus importantes :")
    print(importances.head(10))

modele_rf =  train_arbre_aleatoire(x_train, y_train)
modele_gbm = train_GBM(x_train, y_train)    
modele_hgbc = train_HGBC(x_train, y_train)

evaluer_modele(modele_rf, "Random Forest", x_train, y_train, x_test, y_test)
evaluer_modele(modele_gbm, "Gradient Boosting", x_train, y_train, x_test, y_test)
evaluer_modele(modele_hgbc, "Hist Gradient Boosting", x_train, y_train, x_test, y_test)




from pathlib import Path
import joblib

# 1. Chemin vers balthru/models/modele_hgbc_v1.joblib
chemin_sauvegarde = Path(__file__).resolve().parents[2] / "models" / "modele_hgbc_v1.joblib"

# 2. Crée le dossier "models" automatiquement s'il n'existe pas
chemin_sauvegarde.parent.mkdir(parents=True, exist_ok=True)

# 3. Enregistre le modèle entraîné + l'ordre exact de ses colonnes
pack_modele = {
    "modele": modele_hgbc,
    "colonnes": list(x_train.columns),
}

joblib.dump(pack_modele, chemin_sauvegarde)
print(f"\nModèle enregistré avec succès dans : {chemin_sauvegarde}")