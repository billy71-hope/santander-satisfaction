"""Lire, inventorier, contrôler la qualité (séance 1).

Ce module ne transforme aucune colonne : il lit, compte, et écarte des LIGNES
(doublons stricts). Toute transformation de colonne est dans `preparation.py`.
"""
import numpy as np
import pandas as pd

import config


def charger(chemin):
    """Lit un CSV du sujet. Vérifie la présence de l'identifiant."""
    table = pd.read_csv(chemin)
    if config.IDENTIFIANT not in table.columns:
        raise ValueError(f"{chemin} : colonne {config.IDENTIFIANT} absente")
    return table


def variables(table):
    """Colonnes explicatives : tout sauf l'identifiant et la cible."""
    return [c for c in table.columns if c not in (config.IDENTIFIANT, config.CIBLE)]


def doublons_stricts(table):
    """Masque des lignes dont (variables + cible) existent déjà plus haut. L'ID est ignoré."""
    colonnes = variables(table) + ([config.CIBLE] if config.CIBLE in table.columns else [])
    return table.duplicated(subset=colonnes, keep="first")


def controler(table, dedoublonner=False):
    """Contrôle qualité : arrête le pipeline si la table n'est pas celle attendue.

    Décision 1.7 — les doublons stricts sont GARDÉS par défaut. Ce sont des clients
    distincts (ID différents) au même profil, presque toujours des comptes vides ;
    a_decider en contient autant (1 130 dossiers identiques à un dossier de train).
    Les retirer rendrait le contrôle moins ressemblant à la table à décider.
    """
    if table[config.IDENTIFIANT].duplicated().any():
        raise ValueError("identifiants en double")
    if config.CIBLE in table.columns:
        valeurs = set(table[config.CIBLE].unique())
        if not valeurs <= {0, 1}:
            raise ValueError(f"cible hors de {{0, 1}} : {valeurs}")
    if dedoublonner:
        table = table.loc[~doublons_stricts(table)]
    return table.reset_index(drop=True)


def inventaire(table):
    """Résumé chiffré de la table (étapes 1.1 à 1.7). Renvoie un dict, n'écrit rien."""
    cols = variables(table)
    x = table[cols]
    nb_distinctes = x.nunique()
    sentinelles = x.isin(config.SENTINELLES).sum()
    resume = {
        "lignes": len(table),
        "colonnes": table.shape[1],
        "variables": len(cols),
        "types": x.dtypes.astype(str).value_counts().to_dict(),
        "constantes": int((nb_distinctes <= 1).sum()),
        "valeurs_vides": int(x.isna().sum().sum()),
        "colonnes_avec_sentinelle": int((sentinelles > 0).sum()),
        "cellules_sentinelles": int(sentinelles.sum()),
        "doublons_stricts": int(doublons_stricts(table).sum()),
    }
    if config.CIBLE in table.columns:
        resume["taux_mecontents"] = float(table[config.CIBLE].mean())
    return resume


def afficher_inventaire(resume, nom="table"):
    print(f"--- Inventaire : {nom}")
    for cle, valeur in resume.items():
        if isinstance(valeur, float):
            valeur = f"{valeur:.4f}"
        print(f"  {cle:<26} {valeur}")


def segments(table):
    """Segments lisibles pour l'analyse d'erreurs (4.9). Calculés sur les colonnes BRUTES."""
    montants = [c for c in table.columns if c.startswith(("saldo_", "imp_"))]
    sans_montant = (table[montants].replace(list(config.SENTINELLES), 0) == 0).all(axis=1)
    age = pd.cut(table["var15"], bins=[0, 25, 35, 50, 200],
                 labels=["moins de 25", "25-34", "35-49", "50 et plus"], right=False)
    return pd.DataFrame({
        "sans_montant": np.where(sans_montant, "aucun solde ni opération", "au moins un montant"),
        "var15": age.astype(str),
        "var3": np.where(table["var3"] == 2, "var3 = 2 (majoritaire)", "var3 autre"),
    }, index=table.index)
