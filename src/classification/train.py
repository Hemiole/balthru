from sklearn.ensemble import (RandomForestClassifier,GradientBoostingClassifier,HistGradientBoostingClassifier)


def train (x_train, y_train,modele):
    if modele == "Random Forest":
        modele_rf = RandomForestClassifier(
            n_estimators=200, 
            criterion='gini',
            max_depth=12,
            min_samples_split=2,
            min_samples_leaf=1,
            min_weight_fraction_leaf=0.0,
            max_features='sqrt',
            max_leaf_nodes=None,
            min_impurity_decrease=0.0,
            bootstrap=True,
            oob_score=False,
            n_jobs=None,
            random_state=None,
            verbose=0,
            warm_start=False,
            class_weight=None,
            ccp_alpha=0.0,
            max_samples=None,)
        return(modele_rf.fit(x_train, y_train))


    if modele == "Gradient Boosting":
        modele_gbm = GradientBoostingClassifier(
            loss='log_loss',
            learning_rate=0.1,
            n_estimators=100,
            subsample=1.0,
            criterion='deprecated',
            min_samples_split=2,
            min_samples_leaf=1,
            min_weight_fraction_leaf=0.0,
            max_depth=3,
            min_impurity_decrease=0.0,
            init=None,
            random_state=None,
            max_features=None,
            verbose=0,
            max_leaf_nodes=None,
            warm_start=False,
            validation_fraction=0.1,
            n_iter_no_change=None,
            tol=0.0001,
            ccp_alpha=0.0)
        return(modele_gbm.fit(x_train, y_train))

    if modele == "Hist Gradient Boosting":
        modele_hgbc = HistGradientBoostingClassifier(
            loss='log_loss',
            learning_rate=0.1,
            max_iter=100,
            max_leaf_nodes=31,
            max_depth=None,
            min_samples_leaf=20,
            l2_regularization=0.0,
            max_bins=255,
            categorical_features=None,
            monotonic_cst=None,
            warm_start=False,
            early_stopping=True,
            scoring='loss',
            validation_fraction=0.1,
            n_iter_no_change=10,
            tol=1e-07,
            verbose=0)
        return(modele_hgbc.fit(x_train, y_train))


from pathlib import Path
import joblib

def sauvgarde (modele, nom_modele, x_train, y_train, x_test, y_test):
    """Sauvegarde un modele de classification et ses données associées."""
    chemin_sauvegarde = Path(f"models/{nom_modele}.joblib")
    pack_modele = {
        "modele": modele,
        "x_train": x_train,
        "y_train": y_train,
        "x_test": x_test,
        "y_test": y_test
    }
    joblib.dump(pack_modele, chemin_sauvegarde)
    print(f"\nModèle enregistré avec succès dans : {chemin_sauvegarde}")