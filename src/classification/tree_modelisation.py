from pathlib import Path
import matplotlib.pyplot as plt
from sklearn.tree import export_text, plot_tree


def visualiser_arbre(modele, nom_modele,verssion, colonnes, max_depth):
    """Affiche en texte et sauvegarde en image PNG le premier arbre du modèle."""
    # 1. Sélection de l'arbre selon l'algorithme
    if nom_modele == "Random Forest":
        arbre = modele.estimators_[0]
        noms_classes = ["Non compatible (0)", "Compatible (1)"]
    elif nom_modele == "Gradient Boosting":
        arbre = modele.estimators_[0, 0]
        noms_classes = None  # Arbre de régression interne
    else:
        return

    # 2. Sauvegarde de l'image 
    chemin_img = Path(f"figures/arbre_{nom_modele.replace(' ', '_')}{verssion}.svg")
    chemin_img.parent.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(140, 45))
    plot_tree(
        arbre,
        feature_names=list(colonnes),
        class_names=noms_classes,
        filled=True,
        rounded=True,
        max_depth=max_depth,  
        fontsize=6,
    )
    plt.savefig(chemin_img, format="svg", bbox_inches="tight")
    plt.close()