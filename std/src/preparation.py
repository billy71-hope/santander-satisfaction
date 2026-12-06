"""LA préparation, une seule (étapes 2.4, 3.1 à 3.6).

Deux fonctions publiques, et pas une de plus :

    etat = ajuster(apprentissage, options)   # APPREND sur l'apprentissage seul
    x    = preparer(table, etat)             # APPLIQUE, sans jamais réapprendre

`preparer` est l'unique endroit où une colonne est transformée. L'entraînement, le
contrôle, la soumission et le test des cinq lignes brutes l'appellent tous.

Chaque traitement est une paire (apprendre, appliquer). `ajuster` enchaîne
apprendre puis appliquer ; `preparer` n'enchaîne que appliquer, avec ce qui a
été appris. Les deux parcourent la MÊME liste de traitements : ils ne peuvent
pas diverger.
"""
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

import config

# Options par défaut : ce sont les décisions de l'équipe (séances 1 et 3).
OPTIONS_PAR_DEFAUT = {
    "colonnes_exclues": [],            # variables retirées à la main (essais 4.1)
    "sentinelles": True,               # 3.1 : les sentinelles sont des trous, pas des montants
    "retirer_constantes": True,        # 1.4 : une colonne constante ne sépare rien
    "retirer_colonnes_jumelles": True, # 1.7 : 41 colonnes copies exactes d'une autre
    "retirer_quasi_constantes": False, # essai 4.8
    "seuil_quasi_constante": 0.999,
    "encodage_var3": "code",           # 3.3 : "code" | "frequence" | "unechaud"
    "compter_zeros": True,             # 1.6 : « beaucoup de zéros » est une information
    "echelle": False,                  # 3.4 : seulement pour le modèle linéaire
}


@dataclass
class Etat:
    """Tout ce qui a été appris sur l'apprentissage. Rien d'autre."""
    options: dict
    colonnes_entree: list
    appris: dict = field(default_factory=dict)
    colonnes_sortie: list = field(default_factory=list)


# --- Les traitements, dans l'ordre -----------------------------------------------
# Chacun : apprendre(x, options) -> paramètres ; appliquer(x, paramètres, options) -> x

def _apprendre_exclusion(x, o):
    return [c for c in o["colonnes_exclues"] if c in x.columns]


def _appliquer_exclusion(x, p, o):
    return x.drop(columns=p)


def _apprendre_zeros(x, o):
    montants = [c for c in x.columns if c.startswith(("saldo_", "imp_"))]
    return {"montants": montants, "toutes": list(x.columns)} if o["compter_zeros"] else None


def _appliquer_zeros(x, p, o):
    if p is None:
        return x
    x = x.copy()
    x["nb_zeros"] = (x[p["toutes"]] == 0).sum(axis=1)
    x["sans_montant"] = (x[p["montants"]].isin((0,) + config.SENTINELLES)).all(axis=1).astype(int)
    return x


def _apprendre_sentinelles(x, o):
    """3.1 — une décision par colonne touchée. var3 : remplacée par sa valeur la plus
    fréquente ; delta_* (9999999999 = hausse depuis zéro, ratio infini) : remplacée par
    le plus grand ratio fini observé, pour garder l'ordre « plus forte hausse »."""
    if not o["sentinelles"]:
        return None
    decisions = {}
    for c in x.columns:
        touchees = x[c].isin(config.SENTINELLES)
        if not touchees.any():
            continue
        valides = x.loc[~touchees, c]
        if c == "var3":
            decisions[c] = ("valeur la plus fréquente", float(valides.mode().iloc[0]))
        else:
            decisions[c] = ("plus grand ratio fini", float(valides.max()))
    return decisions


def _appliquer_sentinelles(x, p, o):
    if p is None:
        return x
    x = x.copy()
    for c, (_, valeur) in p.items():
        if c in x.columns:
            x[c] = x[c].mask(x[c].isin(config.SENTINELLES), valeur)
    return x


def _apprendre_retraits(x, o):
    retirer = []
    if o["retirer_constantes"]:
        retirer += list(x.columns[x.nunique(dropna=False) <= 1])
    if o["retirer_quasi_constantes"]:
        part_mode = x.apply(lambda s: s.value_counts(normalize=True, dropna=False).iloc[0])
        retirer += [c for c in x.columns[part_mode >= o["seuil_quasi_constante"]] if c not in retirer]
    if o["retirer_colonnes_jumelles"]:
        restantes = x.drop(columns=retirer)
        jumelles = restantes.T.duplicated(keep="first")
        retirer += list(restantes.columns[jumelles.values])
    # var3 n'est jamais retirée ici : son sort est décidé par l'encodage
    return [c for c in retirer if c != "var3"]


def _appliquer_retraits(x, p, o):
    return x.drop(columns=[c for c in p if c in x.columns])


def _apprendre_var3(x, o):
    """3.3 — var3 est un code (≈ 200 valeurs, une écrasante majoritaire) : une catégorie."""
    if "var3" not in x.columns:
        return None
    mode = o["encodage_var3"]
    if mode == "frequence":
        return {"frequences": x["var3"].value_counts(normalize=True).to_dict()}
    if mode == "unechaud":
        return {"modalites": list(x["var3"].value_counts().index[:10])}
    return None


def _appliquer_var3(x, p, o):
    if p is None:
        return x
    x = x.copy()
    if "frequences" in p:
        x["var3"] = x["var3"].map(p["frequences"]).fillna(0.0)
    else:
        for m in p["modalites"]:
            x[f"var3_{int(m)}"] = (x["var3"] == m).astype(int)
        x["var3_autre"] = (~x["var3"].isin(p["modalites"])).astype(int)
        x = x.drop(columns="var3")
    return x


def _apprendre_trous(x, o):
    """Filet de sécurité 3.6 : une table brute peut contenir des vides. Médiane de l'apprentissage."""
    return x.median().to_dict()


def _appliquer_trous(x, p, o):
    return x.fillna(p)


def _apprendre_echelle(x, o):
    if not o["echelle"]:
        return None
    ecart = x.std(ddof=0).replace(0, 1.0)
    return {"moyenne": x.mean(), "ecart": ecart}


def _appliquer_echelle(x, p, o):
    if p is None:
        return x
    return (x - p["moyenne"]) / p["ecart"]


TRAITEMENTS = [
    ("exclusion", _apprendre_exclusion, _appliquer_exclusion),
    ("zeros", _apprendre_zeros, _appliquer_zeros),
    ("sentinelles", _apprendre_sentinelles, _appliquer_sentinelles),
    ("retraits", _apprendre_retraits, _appliquer_retraits),
    ("var3", _apprendre_var3, _appliquer_var3),
    ("trous", _apprendre_trous, _appliquer_trous),
    ("echelle", _apprendre_echelle, _appliquer_echelle),
]


def _variables(table):
    return [c for c in table.columns if c not in (config.IDENTIFIANT, config.CIBLE)]


def options_completes(options=None):
    o = dict(OPTIONS_PAR_DEFAUT)
    o.update(options or {})
    return o


def ajuster(apprentissage, options=None):
    """Apprend chaque traitement sur l'APPRENTISSAGE seul. Ne voit jamais le contrôle."""
    o = options_completes(options)
    colonnes = _variables(apprentissage)
    etat = Etat(options=o, colonnes_entree=colonnes)
    x = apprentissage[colonnes].astype("float64")
    for nom, apprendre, appliquer in TRAITEMENTS:
        etat.appris[nom] = apprendre(x, o)
        x = appliquer(x, etat.appris[nom], o)
    etat.colonnes_sortie = list(x.columns)
    return etat


def preparer(table, etat):
    """LA fonction de préparation. Accepte une table brute (avec ou sans ID / TARGET)."""
    manquantes = [c for c in etat.colonnes_entree if c not in table.columns]
    if manquantes:
        raise ValueError(f"colonnes absentes de la table : {manquantes[:5]}…")
    x = table[etat.colonnes_entree].astype("float64")
    for nom, _, appliquer in TRAITEMENTS:
        x = appliquer(x, etat.appris[nom], etat.options)
    return x[etat.colonnes_sortie]          # même ordre de colonnes, toujours


# Noms du squelette du cours (main.py) : mêmes fonctions.
def appliquer(etat, table):
    return preparer(table, etat)


def journal_trous(etat):
    """3.1 — une ligne par colonne touchée par une sentinelle : la décision écrite."""
    decisions = etat.appris.get("sentinelles") or {}
    lignes = [{"colonne": c, "decision": d, "valeur_de_remplacement": v,
               "apprise_sur": "apprentissage"} for c, (d, v) in decisions.items()]
    return pd.DataFrame(lignes, columns=["colonne", "decision", "valeur_de_remplacement", "apprise_sur"])


def liste_traitements(etat):
    """2.4 — chaque traitement, ce qu'il apprend, et sur quelle partie."""
    descriptions = {
        "exclusion": "liste fixe, rien à apprendre",
        "zeros": "rien à apprendre (comptage ligne par ligne)",
        "sentinelles": "valeur de remplacement par colonne",
        "retraits": "colonnes constantes et jumelles",
        "var3": "table de fréquences / modalités de var3",
        "trous": "médiane de chaque colonne",
        "echelle": "moyenne et écart-type de chaque colonne",
    }
    return pd.DataFrame([
        {"traitement": nom, "ce_qui_est_appris": descriptions[nom],
         "actif": etat.appris[nom] is not None and etat.appris[nom] != [],
         "appris_sur": "apprentissage seul", "applique_a": "apprentissage, contrôle, a_decider"}
        for nom, _, _ in TRAITEMENTS
    ])
