from src.classification.train import (train, sauvgarde)
from src.classification.data_setting import data_setting
from src.classification.evaluate import evaluer_modele  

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
    modele = modeles [3]
    IA = train(x_train, y_train, modele)
    auc_test = evaluer_modele(IA, modele, x_train, y_train, x_test, y_test)
    print(auc_test)
    if auc_test >= 0.79:
        sauvgarde(IA, modele, x_train, y_train, x_test, y_test)

main()
    
