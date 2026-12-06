"""LE REGISTRE DES ESSAIS : une fonction nommée par essai (séance 4).

Un essai est une MUTATION nommée du contexte de référence. La fonction décrit la
mutation et rien d'autre : la préparation, l'entraînement et la mesure ne changent
pas, c'est ce qui rend les scores comparables.

L'« attendu » est écrit dans le registre AVANT de lancer l'essai. Il n'est jamais
corrigé après coup : c'est la règle de la séance 4.

    python main.py --etape essai --nom retirer_var15
"""
import time
from dataclasses import dataclass, field, replace
from datetime import date

import numpy as np

import config
from src import decoupage, donnees, mesures, modeles, preparation


# --- Le contexte : tout ce qui définit une expérience ------------------------------

@dataclass(frozen=True)
class Contexte:
    famille: str = modeles.FAMILLE_RETENUE
    parametres: dict = field(default_factory=dict)
    options: dict = field(default_factory=dict)       # options de preparation.ajuster
    graine: int = config.GRAINE_MODELE

    def sans_colonnes(self, colonnes):
        o = dict(self.options)
        o["colonnes_exclues"] = list(o.get("colonnes_exclues", [])) + list(colonnes)
        return replace(self, options=o)

    def avec_parametre(self, nom, valeur):
        return replace(self, parametres={**self.parametres, nom: valeur})

    def avec_option(self, nom, valeur):
        return replace(self, options={**self.options, nom: valeur})

    def avec_famille(self, famille, parametres=None):
        return replace(self, famille=famille, parametres=dict(parametres or {}))

    def options_effectives(self):
        """3.4 — la mise à l'échelle suit le besoin de la famille, sauf choix explicite."""
        o = {"echelle": modeles.BESOIN_ECHELLE[self.famille]}
        o.update(self.options)
        return o


REFERENCE = Contexte()


# --- Données : chargées une fois par processus ---------------------------------------

_CACHE = {}


def tables(graine_decoupage=config.GRAINE_DECOUPAGE):
    """(apprentissage, controle) bruts, toujours le même découpage par défaut."""
    if "train" not in _CACHE:
        _CACHE["train"] = donnees.controler(donnees.charger(config.CHEMIN_TRAIN))
    cle = ("decoupe", graine_decoupage)
    if cle not in _CACHE:
        _CACHE[cle] = decoupage.separer(_CACHE["train"], graine=graine_decoupage)
    return _CACHE[cle]


def evaluer(contexte=REFERENCE, graine_decoupage=config.GRAINE_DECOUPAGE, renvoyer_tout=False):
    """Prépare (appris sur l'apprentissage), entraîne, mesure l'AUC sur le contrôle."""
    apprentissage, controle = tables(graine_decoupage)
    debut = time.perf_counter()
    etat = preparation.ajuster(apprentissage, contexte.options_effectives())
    x_app = preparation.preparer(apprentissage, etat)
    x_ctrl = preparation.preparer(controle, etat)
    modele = modeles.entrainer(x_app, apprentissage[config.CIBLE], contexte.graine,
                               contexte.famille, contexte.parametres)
    proba = modeles.predire(modele, x_ctrl)
    auc = mesures.calculer(controle[config.CIBLE], proba)
    duree = time.perf_counter() - debut
    if renvoyer_tout:
        return {"auc": auc, "duree_s": duree, "etat": etat, "modele": modele,
                "proba": proba, "controle": controle, "nb_variables": x_app.shape[1]}
    return auc


def tirages_bruit(contexte=REFERENCE, n=config.NB_TIRAGES_BRUIT):
    """2.2 — le MÊME modèle sur n découpages différents (graines 0 à n-1)."""
    return [evaluer(contexte, graine_decoupage=g) for g in range(n)]


# --- Le registre ----------------------------------------------------------------------

ESSAIS = {}


def essai(nom, etape, attendu, auteur, unite="auc"):
    def enregistrer(fonction):
        ESSAIS[nom] = {"fonction": fonction, "etape": etape, "attendu": attendu,
                       "auteur": auteur, "unite": unite}
        return fonction
    return enregistrer


@essai("retirer_var15", "4.1", auteur="Alvine",
       attendu="baisse de l'AUC d'environ 0,005 : var15 est la meilleure variable seule (0,70), "
               "mais une partie de son information se retrouve dans les soldes")
def _retirer_var15(contexte):
    """Mutation : on retire var15 du jeu de variables."""
    return contexte.sans_colonnes(["var15"])


@essai("sans_traitement_sentinelles", "4.2", auteur="Albert",
       attendu="dans le bruit (|delta| < 0,002) : 1 030 cellules touchées sur 18 millions (train), "
               "et un arbre isole déjà une valeur extrême")
def _sans_sentinelles(contexte):
    """Mutation : on défait la décision 1.5 / 3.1, les sentinelles restent des nombres."""
    return contexte.avec_option("sentinelles", False)


@essai("feuilles_63", "4.3", auteur="Hope",
       attendu="baisse d'environ 0,003 : passer de 31 à 63 feuilles par arbre fait "
               "surapprendre sur seulement 1 925 mécontents")
def _feuilles_63(contexte):
    """Mutation : max_leaf_nodes passe de 31 (défaut) à 63."""
    return contexte.avec_parametre("max_leaf_nodes", 63)


@essai("feuilles_min_200", "4.4", auteur="Yoann",
       attendu="hausse d'environ 0,003 : 200 clients minimum par feuille lissent le bruit "
               "d'une cible rare")
def _feuilles_min_200(contexte):
    """Mutation : min_samples_leaf passe de 20 (défaut) à 200, seul."""
    return contexte.avec_parametre("min_samples_leaf", 200)


@essai("famille_foret", "4.5", auteur="Alvine",
       attendu="baisse d'environ 0,01 : à préparation égale, la forêt classe moins finement "
               "que le boosting sur une cible à 4 %")
def _famille_foret(contexte):
    """Mutation : boosting → forêt aléatoire, même préparation."""
    return contexte.avec_famille("foret")


@essai("var3_frequence", "4.6", auteur="Albert",
       attendu="dans le bruit : var3 vaut 2 pour la très grande majorité des clients, "
               "son encodage ne change presque rien")
def _var3_frequence(contexte):
    """Mutation : var3 encodée par la fréquence de sa modalité au lieu de son code."""
    return contexte.avec_option("encodage_var3", "frequence")


@essai("seuil_cout_r10", "4.7", auteur="Hope", unite="cout",
       attendu="le seuil qui minimise le coût (ratio 10) baisse le coût total d'au moins 20 % "
               "par rapport au seuil 0,5, qui ne rappelle presque personne")
def _seuil_cout(contexte):
    """Mutation : la décision passe du seuil 0,5 au seuil de coût minimal. Le modèle ne change pas."""
    return contexte


@essai("retirer_quasi_constantes", "4.8", auteur="Yoann",
       attendu="dans le bruit : ces colonnes ont la même valeur pour au moins 99,9 % des "
               "clients, elles ne séparent presque personne")
def _retirer_quasi_constantes(contexte):
    """Mutation : on retire aussi les colonnes quasi constantes (≥ 99,9 % d'une valeur)."""
    return contexte.avec_option("retirer_quasi_constantes", True)


# --- Lancer un essai --------------------------------------------------------------------

def _reference():
    """La référence est mesurée une fois par processus (elle est déterministe)."""
    if "reference" not in _CACHE:
        _CACHE["reference"] = evaluer(REFERENCE, renvoyer_tout=True)
    return _CACHE["reference"]


def lancer(nom, barre_auc, auteur=None):
    """Mesure la référence et la mutation sur le MÊME contrôle, rend la ligne du journal."""
    if nom not in ESSAIS:
        raise KeyError(f"essai inconnu : {nom}. Disponibles : {', '.join(ESSAIS)}")
    fiche = ESSAIS[nom]
    mute = fiche["fonction"](REFERENCE)

    if fiche["unite"] == "cout":
        ref = _reference()
        y = ref["controle"][config.CIBLE].values
        rappel_05 = ref["proba"] >= 0.5
        meilleur = mesures.meilleur_seuil(y, ref["proba"])
        rappel_opt = ref["proba"] >= meilleur["seuil"]
        reference = mesures.cout(y, rappel_05)["cout"]
        obtenu = meilleur["cout"]
        barre = mesures.barre_cout(y, rappel_05, rappel_opt)
        erreur = True
        detail = f" | seuil {meilleur['seuil']:.4f}, {meilleur['appels']} appels, {meilleur['trouves']} trouvés"
    else:
        reference = _reference()["auc"]
        obtenu = evaluer(mute)
        barre = barre_auc
        erreur = False
        detail = ""

    delta = obtenu - reference
    return {
        "date": date.today().isoformat(),
        "etape": fiche["etape"],
        "nom": nom,
        "attendu": fiche["attendu"] + detail,
        "reference": round(float(reference), 4),
        "obtenu": round(float(obtenu), 4),
        "delta": round(float(delta), 4),
        "barre": round(float(barre), 4),
        "verdict": mesures.verdict(delta, barre, erreur=erreur),
        "auteur": auteur or fiche["auteur"],
    }


def ligne_reference(barre_auc, plancher_auc, auteur="Hope"):
    """2.7 — la première ligne du journal : le modèle sans réglage contre le plancher."""
    auc = evaluer(REFERENCE)
    delta = auc - plancher_auc
    return {
        "date": date.today().isoformat(),
        "etape": "2.7",
        "nom": "reference_boosting_sans_reglage",
        "attendu": "battre le plancher (var15) d'au moins 0,05 avec toutes les variables",
        "reference": round(plancher_auc, 4),
        "obtenu": round(auc, 4),
        "delta": round(delta, 4),
        "barre": round(barre_auc, 4),
        "verdict": mesures.verdict(delta, barre_auc),
        "auteur": auteur,
    }


def familles(contexte=REFERENCE):
    """3.7 à 3.11 — quatre familles, même préparation, même découpage."""
    lignes = []
    for etape, famille in (("3.7", "lineaire"), ("3.8", "arbre"), ("3.9", "foret"), ("3.10", "boosting")):
        r = evaluer(contexte.avec_famille(famille), renvoyer_tout=True)
        lignes.append({"etape": etape, "famille": famille,
                       "modele": type(r["modele"]).__name__,
                       "mise_a_l_echelle": modeles.BESOIN_ECHELLE[famille],
                       "nb_variables": r["nb_variables"],
                       "auc_controle": round(r["auc"], 4), "duree_s": round(r["duree_s"], 1)})
    return lignes


def moyenne_ecart(scores):
    s = np.asarray(scores)
    return float(s.mean()), float(s.std(ddof=1))
