"""L'enchaînement des étapes du pipeline, appelé par main.py.

main.py ne fait que lire les arguments et appeler ces fonctions ; tout ce qui
touche aux données passe ici, puis par les modules spécialisés.
"""
import pandas as pd

import config
from src import decoupage, donnees, essais, mesures, modeles, preparation, rapport


def inventaire():
    return {chemin.name: donnees.inventaire(donnees.charger(chemin))
            for chemin in (config.CHEMIN_TRAIN, config.CHEMIN_TEST)}


def _decoupe():
    return decoupage.separer(donnees.controler(donnees.charger(config.CHEMIN_TRAIN)))


def preparer():
    apprentissage, _ = _decoupe()
    etat = preparation.ajuster(apprentissage)                     # appris sur l'apprentissage SEUL
    table = preparation.preparer(apprentissage, etat).assign(**{config.CIBLE: apprentissage[config.CIBLE].values})
    config.SORTIES.mkdir(parents=True, exist_ok=True)
    chemin = config.CHEMIN_TABLE_PREPAREE.with_suffix(".parquet")
    try:
        table.to_parquet(chemin, index=False)
    except ImportError:                                           # pyarrow absent : pickle
        chemin = chemin.with_suffix(".pkl")
        table.to_pickle(chemin)
    preparation.journal_trous(etat).to_csv(config.CHEMIN_JOURNAL_TROUS, index=False)
    return {"lignes": table.shape[0], "variables": table.shape[1] - 1, "chemin": chemin}


def entrainer(graine=config.GRAINE_MODELE):
    apprentissage, controle = _decoupe()
    etat = preparation.ajuster(apprentissage)
    x_app = preparation.preparer(apprentissage, etat)
    x_ctrl = preparation.preparer(controle, etat)                 # appliqué, jamais réajusté
    modele = modeles.entrainer(x_app, apprentissage[config.CIBLE], graine)
    proba = modeles.predire(modele, x_ctrl)
    score = mesures.calculer(controle[config.CIBLE], proba)
    choix = mesures.meilleur_seuil(controle[config.CIBLE].values, proba)
    plancher = mesures.plancher(apprentissage, controle)
    modeles.sauver({"etat": etat, "modele": modele, "seuil": choix["seuil"],
                    "auc_controle": score, "graine": graine}, config.CHEMIN_MODELE)
    return {"auc": score, "plancher": plancher, "ecart": score - plancher["auc_controle"],
            "seuil": choix}


def predire():
    if not config.CHEMIN_MODELE.exists():
        raise FileNotFoundError("aucun modèle enregistré : lancer d'abord --etape entrainer")
    return rapport.ecrire_soumission(modeles.charger(config.CHEMIN_MODELE))


def bruit():
    scores = essais.tirages_bruit()
    moyenne, ecart = essais.moyenne_ecart(scores)
    info = {"tirages": len(scores), "scores": [round(s, 4) for s in scores],
            "moyenne": round(moyenne, 4), "ecart_type": round(ecart, 4)}
    rapport.sauver_barre(info)
    return info


def barre_courante():
    info = rapport.lire_barre() or bruit()
    return info["ecart_type"]


def plancher_et_reference(auteur=None):
    apprentissage, controle = essais.tables()
    p = mesures.plancher(apprentissage, controle)
    ligne = essais.ligne_reference(barre_courante(), p["auc_controle"], auteur or "Hope")
    rapport.ecrire_ligne_essai(ligne)
    return p, ligne


def familles():
    lignes = essais.familles()
    pd.DataFrame(lignes).to_csv(config.CHEMIN_FAMILLES, index=False)
    return lignes


def essai(nom, auteur=None):
    ligne = essais.lancer(nom, barre_courante(), auteur)
    rapport.ecrire_ligne_essai(ligne)
    return ligne
