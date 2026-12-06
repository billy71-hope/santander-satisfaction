"""La métrique, le plancher, la barre de bruit, le coût (étapes 1.10 à 1.12, 2.2, 2.3, 4.7).

Ce module ne lit rien sur le disque : il reçoit des vecteurs et rend des chiffres.
"""
import numpy as np
from sklearn.metrics import roc_auc_score

import config


def calculer(y_vrai, score):
    """Métrique du projet : AUC ROC. Elle juge le CLASSEMENT des clients, pas un seuil.
    Plus haut = mieux ; 0,5 = hasard."""
    return float(roc_auc_score(y_vrai, score))


# --- Plancher (2.3) ---------------------------------------------------------------

def sens_regle(apprentissage, variable=config.VARIABLE_PLANCHER):
    """Le sens de la règle (grand = mécontent, ou l'inverse) se choisit sur l'apprentissage."""
    auc = calculer(apprentissage[config.CIBLE], apprentissage[variable])
    return 1 if auc >= 0.5 else -1


def score_regle(table, variable=config.VARIABLE_PLANCHER, sens=1):
    """La règle sans modèle : on trie les clients sur une seule colonne brute."""
    return sens * table[variable].astype(float).values


def plancher(apprentissage, controle, variable=config.VARIABLE_PLANCHER):
    sens = sens_regle(apprentissage, variable)
    auc = calculer(controle[config.CIBLE], score_regle(controle, variable, sens))
    return {"regle": f"trier par {variable} ({'décroissant' if sens > 0 else 'croissant'})",
            "variable": variable, "sens": sens, "auc_controle": auc}


def regle_sans_variable(controle):
    """1.10 — la règle qui n'utilise AUCUNE variable : tout le monde a le même score."""
    return calculer(controle[config.CIBLE], np.zeros(len(controle)))


# --- Barre de bruit (2.2) -----------------------------------------------------------

def barre_de_bruit(scores):
    """Écart-type (ddof=1) des AUC du même modèle sur plusieurs tirages du découpage."""
    scores = np.asarray(scores, dtype=float)
    return float(scores.std(ddof=1))


def verdict(delta, barre, erreur=False):
    """Règle du cours. Pour l'AUC (plus haut = mieux), un delta négatif au-delà de la barre
    est une dégradation. Pour un coût (erreur=True), c'est un delta positif."""
    if abs(delta) <= barre:
        return "dans le bruit"
    degrade = delta > 0 if erreur else delta < 0
    return "degrade" if degrade else "reel"


# --- Coût et seuil (1.12, 4.7) ------------------------------------------------------

def cout(y_vrai, rappeles, ratio=config.RATIO_COUT):
    """Coût total : appels inutiles × 1 + mécontents ratés × ratio."""
    y = np.asarray(y_vrai)
    r = np.asarray(rappeles).astype(bool)
    inutiles = int((r & (y == 0)).sum())
    rates = int((~r & (y == 1)).sum())
    return {"appels": int(r.sum()), "trouves": int((r & (y == 1)).sum()),
            "inutiles": inutiles, "rates": rates,
            "cout": inutiles * config.COUT_APPEL_INUTILE + rates * ratio}


def meilleur_seuil(y_vrai, proba, ratio=config.RATIO_COUT):
    """Parcourt les seuils possibles et rend celui qui minimise le coût."""
    candidats = np.unique(np.quantile(proba, np.linspace(0, 1, 401)))
    meilleur = None
    for s in candidats:
        c = cout(y_vrai, proba >= s, ratio)
        if meilleur is None or c["cout"] < meilleur["cout"]:
            meilleur = dict(c, seuil=float(s))
    return meilleur


def barre_cout(y_vrai, rappeles_a, rappeles_b, ratio=config.RATIO_COUT, n=300, graine=0):
    """Écart-type, par rééchantillonnage du contrôle, de la DIFFÉRENCE de coût entre deux
    politiques de rappel. Sert de barre de bruit dans l'unité « coût »."""
    rng = np.random.default_rng(graine)
    y = np.asarray(y_vrai)
    a = np.asarray(rappeles_a)
    b = np.asarray(rappeles_b)
    diffs = []
    for _ in range(n):
        i = rng.integers(0, len(y), len(y))
        diffs.append(cout(y[i], b[i], ratio)["cout"] - cout(y[i], a[i], ratio)["cout"])
    return float(np.std(diffs, ddof=1))


# --- Erreurs par segment (4.9) -------------------------------------------------------

def par_segment(y_vrai, proba, rappeles, segment):
    """Pour chaque valeur du segment : effectif, taux de mécontents, AUC, mécontents ratés."""
    import pandas as pd
    d = pd.DataFrame({"y": np.asarray(y_vrai), "p": np.asarray(proba),
                      "r": np.asarray(rappeles).astype(bool), "s": np.asarray(segment)})
    lignes = []
    for valeur, g in d.groupby("s"):
        auc = calculer(g["y"], g["p"]) if g["y"].nunique() == 2 else float("nan")
        mecontents = int(g["y"].sum())
        rates = int(((~g["r"]) & (g["y"] == 1)).sum())
        lignes.append({"segment": valeur, "clients": len(g), "mecontents": mecontents,
                       "taux_mecontents": round(g["y"].mean(), 4), "auc": round(auc, 4),
                       "rates": rates, "part_ratee": round(rates / mecontents, 4) if mecontents else float("nan")})
    return pd.DataFrame(lignes)
