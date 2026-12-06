"""Réglages du projet : chemins, graines, noms de colonnes, coûts.

Aucune donnée, aucun modèle ici : seulement des constantes, lues par tous les modules.
"""
from pathlib import Path

# --- Chemins -----------------------------------------------------------------
DOSSIER_STD = Path(__file__).resolve().parent          # .../santander-satisfaction/std
RACINE_DEPOT = DOSSIER_STD.parent                      # .../santander-satisfaction
DOSSIER_DATA = RACINE_DEPOT / "data"                   # les deux tables du sujet, partagées
CHEMIN_TRAIN = DOSSIER_DATA / "train.csv"
CHEMIN_TEST = DOSSIER_DATA / "a_decider.csv"

SORTIES = DOSSIER_STD / "sorties"
FIGURES = SORTIES / "figures"
CHEMIN_SOUMISSION = SORTIES / "soumission.csv"
CHEMIN_SCORES = SORTIES / "scores_a_decider.csv"       # probabilités, pour le classement
CHEMIN_MODELE = SORTIES / "modele.pkl"
CHEMIN_TABLE_PREPAREE = SORTIES / "table_preparee"     # extension ajoutée selon le format
CHEMIN_ESSAIS = SORTIES / "essais.csv"
CHEMIN_BARRE = SORTIES / "barre_de_bruit.json"
CHEMIN_FAMILLES = SORTIES / "familles.csv"
CHEMIN_JOURNAL_TROUS = SORTIES / "journal_trous.csv"

# --- Colonnes ----------------------------------------------------------------
IDENTIFIANT = "ID"
CIBLE = "TARGET"
SENTINELLES = (-999999, 9999999999)                    # valeurs « manquantes » codées (étape 1.5)
VARIABLE_PLANCHER = "var15"                            # règle métier retenue en 1.10
PLANCHER_METIER = 0.6890                               # AUC de la règle métier (énoncé)

# --- Découpage (étape 2.1) ---------------------------------------------------
GRAINE_DECOUPAGE = 42      # FIXE : le même contrôle pour toute l'équipe et tous les essais
PART_CONTROLE = 0.20

# --- Modèle ------------------------------------------------------------------
GRAINE_MODELE = 42         # modifiable par `python main.py --graine 7`
NB_TIRAGES_BRUIT = 10      # tirages du découpage pour la barre de bruit (étape 2.2)

# --- Coût des erreurs (étape 1.12) -------------------------------------------
# Un appel inutile coûte 1 ; un mécontent raté coûte RATIO_COUT.
# HYPOTHÈSE À FAIRE VALIDER PAR LA BANQUE (l'énoncé ne donne pas le chiffre).
COUT_APPEL_INUTILE = 1
RATIO_COUT = 10

AUTEUR_PAR_DEFAUT = "groupe"
