"""Construire, entraîner, prédire (étapes 2.5, 3.7 à 3.10).

Aucune préparation ici : les modèles reçoivent des tables déjà passées par
`preparation.preparer`.
"""
import pickle

from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier

FAMILLE_RETENUE = "boosting"

# Réglages de départ de chaque famille. Le boosting garde les valeurs par défaut de
# scikit-learn : c'est « le modèle sans réglage » de l'étape 2.5.
PARAMETRES_PAR_DEFAUT = {
    "lineaire": {"C": 1.0, "max_iter": 2000},
    "arbre": {"max_depth": 6, "min_samples_leaf": 50},
    "foret": {"n_estimators": 200, "min_samples_leaf": 10, "max_features": "sqrt"},
    "boosting": {},
}

# 3.4 — seul le modèle linéaire a besoin de variables centrées-réduites.
BESOIN_ECHELLE = {"lineaire": True, "arbre": False, "foret": False, "boosting": False}


def construire(famille=FAMILLE_RETENUE, parametres=None, graine=42):
    p = dict(PARAMETRES_PAR_DEFAUT[famille])
    p.update(parametres or {})
    if famille == "lineaire":
        return LogisticRegression(random_state=graine, **p)
    if famille == "arbre":
        return DecisionTreeClassifier(random_state=graine, **p)
    if famille == "foret":
        return RandomForestClassifier(random_state=graine, n_jobs=-1, **p)
    if famille == "boosting":
        return HistGradientBoostingClassifier(random_state=graine, **p)
    raise ValueError(f"famille inconnue : {famille}")


def entrainer(x, y, graine=42, famille=FAMILLE_RETENUE, parametres=None):
    modele = construire(famille, parametres, graine)
    modele.fit(x, y)
    return modele


def predire(modele, x):
    """Probabilité d'être mécontent (classe 1)."""
    return modele.predict_proba(x)[:, 1]


def sauver(objet, chemin):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with open(chemin, "wb") as f:
        pickle.dump(objet, f)


def charger(chemin):
    # Fichier produit par ce même pipeline (sorties/), jamais un fichier reçu de l'extérieur.
    with open(chemin, "rb") as f:
        return pickle.load(f)
