"""Écrire la soumission, le journal des essais, les figures (étapes 2.6, 2.7, 3.11).

Aucune modélisation ici : on reçoit des chiffres et des modèles déjà entraînés.
"""
import json

import matplotlib
matplotlib.use("Agg")                       # pas d'écran nécessaire
import matplotlib.pyplot as plt
import pandas as pd

import config
from src import donnees, modeles, preparation

COLONNES_ESSAIS = ["date", "etape", "nom", "attendu", "reference", "obtenu",
                   "delta", "barre", "verdict", "auteur"]

# Palette sobre et lisible (contraste AA sur fond blanc)
COULEURS = {"plancher": "#8A8F98", "modele": "#2F5D8A", "retenu": "#1F7A5C", "texte": "#1F2937"}


def ecrire_soumission(paquet, chemin_test=config.CHEMIN_TEST):
    """Prédit a_decider.csv à partir du modèle ENREGISTRÉ (aucun réentraînement).
    soumission.csv : ID,TARGET = la DÉCISION (1 = à rappeler), au seuil de coût minimal.
    scores_a_decider.csv : ID,PROBA, pour classer si le budget d'appels est imposé."""
    brut = donnees.charger(chemin_test)
    x = preparation.preparer(brut, paquet["etat"])
    proba = modeles.predire(paquet["modele"], x)
    config.SORTIES.mkdir(parents=True, exist_ok=True)
    decision = (proba >= paquet["seuil"]).astype(int)
    pd.DataFrame({config.IDENTIFIANT: brut[config.IDENTIFIANT], config.CIBLE: decision}) \
        .to_csv(config.CHEMIN_SOUMISSION, index=False)
    pd.DataFrame({config.IDENTIFIANT: brut[config.IDENTIFIANT], "PROBA": proba.round(6)}) \
        .to_csv(config.CHEMIN_SCORES, index=False)
    return {"lignes": len(brut), "rappeles": int(decision.sum()), "seuil": paquet["seuil"]}


def ecrire_ligne_essai(ligne, chemin=config.CHEMIN_ESSAIS):
    """Ajoute la ligne au journal. Un essai relancé REMPLACE sa ligne (même nom) :
    le journal reste une ligne par essai, toujours à jour."""
    chemin.parent.mkdir(parents=True, exist_ok=True)
    if chemin.exists():
        journal = pd.read_csv(chemin, dtype={"etape": str})
        journal = journal[journal["nom"] != ligne["nom"]]
    else:
        journal = pd.DataFrame(columns=COLONNES_ESSAIS)
    journal = pd.concat([journal, pd.DataFrame([ligne])], ignore_index=True)[COLONNES_ESSAIS]
    journal = journal.sort_values("etape", key=lambda s: s.map(_cle_etape), kind="stable")
    journal.to_csv(chemin, index=False)
    return journal


def _cle_etape(etape):
    return tuple(int(p) for p in str(etape).split("."))


def lire_essais(chemin=config.CHEMIN_ESSAIS):
    return pd.read_csv(chemin, dtype={"etape": str}) if chemin.exists() else pd.DataFrame(columns=COLONNES_ESSAIS)


def sauver_barre(info, chemin=config.CHEMIN_BARRE):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps(info, indent=2, ensure_ascii=False), encoding="utf-8")


def lire_barre(chemin=config.CHEMIN_BARRE):
    return json.loads(chemin.read_text(encoding="utf-8")) if chemin.exists() else None


def figure_comparaison(barres, barre_bruit, chemin=None, titre="AUC sur le contrôle (même découpage)"):
    """2.6 / 4.10 — un graphique, une barre par mesure, avec la barre de bruit."""
    chemin = chemin or config.FIGURES / "comparaison.png"
    chemin.parent.mkdir(parents=True, exist_ok=True)
    noms = [b[0] for b in barres]
    valeurs = [b[1] for b in barres]
    couleurs = [COULEURS.get(b[2], COULEURS["modele"]) for b in barres]
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=120)
    ax.barh(noms, valeurs, color=couleurs, xerr=barre_bruit, capsize=4, ecolor=COULEURS["texte"])
    ax.axvline(config.PLANCHER_METIER, color="#B45309", linestyle="--", linewidth=1.2,
               label=f"plancher métier {config.PLANCHER_METIER:.4f}")
    for i, v in enumerate(valeurs):
        ax.text(v + barre_bruit + 0.005, i, f"{v:.4f}", va="center", fontsize=9, color=COULEURS["texte"])
    ax.set_xlim(0.45, max(valeurs) + 0.07)
    ax.set_xlabel("AUC ROC (plus haut = mieux ; 0,5 = hasard)")
    ax.set_title(titre, fontsize=11, loc="left", color=COULEURS["texte"])
    ax.invert_yaxis()
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="upper right", frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(chemin)
    plt.close(fig)
    return chemin


def figure_essais(journal, chemin=None):
    """Séance 4 — delta de chaque essai, avec sa barre de bruit (AUC seulement)."""
    chemin = chemin or config.FIGURES / "essais.png"
    j = journal[journal["etape"].str.startswith("4") & (journal["nom"] != "seuil_cout_r10")]
    fig, ax = plt.subplots(figsize=(8, 4), dpi=120)
    couleur = j["verdict"].map({"reel": COULEURS["retenu"], "degrade": "#B42318",
                                "dans le bruit": COULEURS["plancher"]})
    ax.barh(j["etape"] + " " + j["nom"], j["delta"], xerr=j["barre"], color=couleur,
            capsize=4, ecolor=COULEURS["texte"])
    ax.axvline(0, color=COULEURS["texte"], linewidth=0.8)
    ax.set_xlabel("delta d'AUC par rapport à la référence (barre = bruit)")
    ax.set_title("Essais de la séance 4", fontsize=11, loc="left")
    ax.invert_yaxis()
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(chemin)
    plt.close(fig)
    return chemin
