"""Point d'entrée du projet — Sujet 05, Santander Satisfaction.

    python main.py                          tout : prépare, entraîne, mesure, écrit la soumission
    python main.py --etape X                une seule étape (voir --help)
    python main.py --etape essai --nom N    lance l'essai N et écrit sa ligne dans sorties/essais.csv

Ce fichier ne calcule rien : il lit les arguments, appelle src/chaine.py, affiche.
"""
import argparse
import sys
import time

import config
from src import chaine, donnees, essais

ETAPES = ["tout", "inventaire", "preparer", "entrainer", "predire",
          "bruit", "plancher", "familles", "essai", "essais"]

AIDE_ETAPES = ("tout | inventaire | preparer | entrainer | predire | bruit (2.2) | "
               "plancher (2.3 + 2.7) | familles (3.7 à 3.11) | essai --nom N | essais (tous)")


def afficher_essai(l):
    print(f"{l['etape']:<4} {l['nom']:<30} {l['reference']} → {l['obtenu']} "
          f"(delta {l['delta']:+.4f}, barre {l['barre']}) : {l['verdict']}")


def main(argv=None):
    p = argparse.ArgumentParser(description="Sujet 05 — détecter les clients mécontents.")
    p.add_argument("--etape", default="tout", choices=ETAPES, help=AIDE_ETAPES)
    p.add_argument("--nom", choices=sorted(essais.ESSAIS), help="nom de l'essai (avec --etape essai)")
    p.add_argument("--graine", type=int, default=config.GRAINE_MODELE, help="graine du modèle")
    p.add_argument("--auteur", default=None, help="qui lance l'essai (colonne auteur)")
    a = p.parse_args(argv)
    if a.etape == "essai" and not a.nom:
        p.error("--etape essai demande --nom")
    debut = time.perf_counter()

    if a.etape in ("tout", "inventaire"):
        for nom, resume in chaine.inventaire().items():
            donnees.afficher_inventaire(resume, nom)
    if a.etape in ("tout", "preparer"):
        r = chaine.preparer()
        print(f"table préparée : {r['lignes']} lignes × {r['variables']} variables → {r['chemin'].name}")
    if a.etape in ("tout", "entrainer"):
        r = chaine.entrainer(a.graine)
        print(f"score de contrôle (AUC) : {r['auc']:.4f} | plancher {r['plancher']['variable']} : "
              f"{r['plancher']['auc_controle']:.4f} | écart {r['ecart']:+.4f}")
        s = r["seuil"]
        print(f"seuil de coût minimal (ratio {config.RATIO_COUT}) : {s['seuil']:.4f} → "
              f"{s['appels']} appels, {s['trouves']} mécontents trouvés, coût {s['cout']}")
    if a.etape in ("tout", "predire"):
        try:
            r = chaine.predire()
        except FileNotFoundError as erreur:
            sys.exit(str(erreur))
        print(f"soumission : {r['lignes']} lignes, {r['rappeles']} clients à rappeler "
              f"(seuil {r['seuil']:.4f}) → sorties/soumission.csv")
    if a.etape == "bruit":
        r = chaine.bruit()
        print(f"barre de bruit : écart-type {r['ecart_type']} sur {r['tirages']} tirages "
              f"(moyenne {r['moyenne']})")
    if a.etape == "plancher":
        plancher, ligne = chaine.plancher_et_reference(a.auteur)
        print(f"plancher : {plancher['regle']} → AUC contrôle {plancher['auc_controle']:.4f}")
        afficher_essai(ligne)
    if a.etape == "familles":
        for l in chaine.familles():
            print(f"{l['etape']:<5} {l['famille']:<9} AUC {l['auc_controle']:.4f} ({l['duree_s']} s)")
    if a.etape == "essai":
        afficher_essai(chaine.essai(a.nom, a.auteur))
    if a.etape == "essais":
        for nom in essais.ESSAIS:
            afficher_essai(chaine.essai(nom, a.auteur))

    print(f"durée : {time.perf_counter() - debut:.1f} s")


if __name__ == "__main__":
    main()
