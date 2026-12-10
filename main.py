from src.classification.train import (train, sauvgarde)
from src.classification.data_setting import data_setting
from src.classification.evaluate import evaluer_modele  
from src.classification.tree_modelisation import visualiser_arbre  

datasets={
    1:"données brutes",
    2:"différences (1 pareille 0, diffréents)",
    3:"différences + tuples brute",
    4:"différences + tuples rangés",
    5:"différences + moyenne + tuples rangés",}

modeles = {
    1:"Random Forest",
    2:"Gradient Boosting",
    3:"Hist Gradient Boosting",}

def main():
    x_train, x_test, y_train, y_test = data_setting(datasets[3])
    modele = modeles [2]
    IA = train(x_train, y_train, modele)
    visualiser_arbre(IA, modele,"_2", x_train.columns, None)
    """auc_test = evaluer_modele(IA, modele, x_train, y_train, x_test, y_test)
    print(auc_test)
    if auc_test > 0.795:
        sauvgarde(IA, modeles [3]+"v3", x_train, y_train, x_test, y_test)"""

if __name__ == "__main__":
    main()
    
