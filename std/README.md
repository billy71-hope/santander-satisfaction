# Projet 05 — Santander Satisfaction · Groupe 8

Repérer les clients qui vont se plaindre (3,96 % de mécontents). Métrique : **AUC ROC**. Plancher métier : **0,6890**.
Ce dossier `std/` contient la **structure de dépôt attendue par le cours** (séances 1 à 4) et le travail de chacun, rangé par porteur.

## Installation

```bash
pip install -r std/requirements.txt
```

Les données sont lues dans `../data/` (`train.csv`, `a_decider.csv`, déjà dans le dépôt).

## Exécution

```bash
cd std
python main.py
```

Le score de contrôle s'affiche, la soumission est écrite dans `sorties/soumission.csv`. Durée mesurée : **≈ 55 s sur CPU** (4 cœurs).

## Les commandes

| Commande | Ce qu'elle fait | Ce qu'elle écrit | Durée |
|---|---|---|---|
| `python main.py` | tout : inventaire, préparation, entraînement, contrôle, soumission | `sorties/soumission.csv` | ≈ 55 s |
| `python main.py --etape inventaire` | inventaire et contrôle qualité | rien (affiché) | 5 s |
| `python main.py --etape preparer` | préparation seule | `sorties/table_preparee.parquet` (ou `.pkl` sans pyarrow), `sorties/journal_trous.csv` | 15 s |
| `python main.py --etape entrainer` | entraînement + score de contrôle + seuil | `sorties/modele.pkl` | 25 s |
| `python main.py --etape predire` | prédiction **depuis le modèle enregistré**, sans réentraîner | `sorties/soumission.csv`, `sorties/scores_a_decider.csv` | 5 s |
| `python main.py --etape bruit` | 2.2 — barre de bruit (10 découpages) | `sorties/barre_de_bruit.json` | ≈ 5 min |
| `python main.py --etape plancher` | 2.3 + 2.7 — plancher et ligne de référence | une ligne dans `sorties/essais.csv` | 40 s |
| `python main.py --etape familles` | 3.7 à 3.11 — les quatre familles | `sorties/familles.csv` | 90 s |
| `python main.py --etape essai --nom <nom>` | un essai nommé de la séance 4 | sa ligne dans `sorties/essais.csv` | 30 à 60 s |
| `python main.py --etape essais` | tous les essais du registre | `sorties/essais.csv` | ≈ 4 min |
| `python main.py --graine 7` | change la graine du modèle, pas le code | — | |
| `python main.py --help` | liste les étapes et les options | — | |

Essais disponibles : `retirer_var15`, `sans_traitement_sentinelles`, `feuilles_63`, `feuilles_min_200`, `famille_foret`, `var3_frequence`, `seuil_cout_r10`, `retirer_quasi_constantes`.

## Structure

```
std/
├── main.py              point d'entrée : lit les arguments, appelle, affiche (aucun calcul)
├── config.py            chemins, graines, noms de colonnes, coût des erreurs
├── src/
│   ├── chaine.py        l'enchaînement des étapes, appelé par main.py
│   ├── donnees.py       charger, inventorier, contrôler la qualité, segments
│   ├── decoupage.py     séparer apprentissage et contrôle (80/20 stratifié, graine 42)
│   ├── preparation.py   LA préparation : ajuster() sur l'apprentissage, preparer() partout
│   ├── modeles.py       linéaire, arbre, forêt, boosting : entraîner, prédire, sauver
│   ├── mesures.py       AUC, plancher, barre de bruit, verdict, coût et seuil, segments
│   ├── essais.py        LE REGISTRE DES ESSAIS : une fonction nommée par essai, attendu écrit avant
│   └── rapport.py       soumission, journal des essais, figures
├── sorties/             tout ce que le code produit (seuls le journal et les tableaux sont versionnés)
├── Alvine_P1/           carnets et tâches de P1
├── Albert_P2/           carnets et tâches de P2
├── Hope_P3/             carnets et tâches de P3
└── Yoann_P4/            carnets et tâches de P4
```

## Répartition des tâches

Même règle que celle du tableau pour la séance 2 : chaque porteur prend une étape, puis celle qui vient quatre rangs plus loin.

| Porteur | Séance 2 | Séance 3 | Séance 4 | Carnets |
|---|---|---|---|---|
| **P1 — Alvine** | 2.1 découpage · 2.5 premier modèle | 3.1 trous · 3.5 fonction unique · 3.9 forêt | 4.1 retirer une variable · 4.5 changer de famille · 4.9 segments | [`Alvine_P1/`](Alvine_P1/) |
| **P2 — Albert** | 2.2 barre de bruit · 2.6 comparaisons | 3.2 cible · 3.6 table brute · 3.10 boosting | 4.2 défaire une décision · 4.6 encodage · 4.10 modèle retenu | [`Albert_P2/`](Albert_P2/) |
| **P3 — Hope** | 2.3 plancher de contrôle · 2.7 tableau d'essais | 3.3 encodage · 3.7 linéaire · 3.11 quatre scores | 4.3 un paramètre · 4.7 seuil | [`Hope_P3/`](Hope_P3/) |
| **P4 — Yoann** | 2.4 étanchéité | 3.4 mise à l'échelle · 3.8 arbre seul | 4.4 second paramètre · 4.8 essai qui n'apporte rien | [`Yoann_P4/`](Yoann_P4/) |

Chaque dossier contient un `TACHES.md` (ce qu'il faut savoir expliquer à l'oral) et un carnet par séance, déjà exécuté.

## Résultats (contrôle : 12 164 clients, 481 mécontents)

| Mesure | AUC |
|---|---|
| Aucune variable | 0,5000 |
| Plancher : trier par `var15` | 0,6903 |
| Régression logistique | 0,7724 |
| Arbre seul | 0,8093 |
| Forêt | 0,8143 |
| **Boosting sans réglage (retenu)** | **0,8291** |

Barre de bruit : **0,0103** (écart-type sur 10 découpages). Le modèle retenu bat le plancher de **13,5 barres** et la forêt de **1,4 barre**.
Décision au seuil de coût minimal (raté = 10 × appel inutile) : **1 723 clients à rappeler** sur 15 204.

## Décisions à faire valider

- **Ratio de coût 10** (`config.RATIO_COUT`) : c'est une hypothèse. La banque doit fixer le chiffre, et le seuil en dépend.
- **Format de la soumission :** `TARGET` est une **décision 0/1**, ce qui suit l'énoncé (« une décision »). Les probabilités sont dans `sorties/scores_a_decider.csv`, au cas où l'enseignant jugerait l'AUC sur le fichier rendu.
- **Doublons gardés (1.7) :** ce sont des clients distincts au même profil, et `a_decider` en contient autant.
