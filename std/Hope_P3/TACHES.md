# Tâches — Hope (P3)

Règle du cours : **un code que tu ne sais pas expliquer n'est pas un travail rendu.** Avant l'oral, relis chaque fonction citée ci-dessous et rejoue la commande de chaque essai.

| Étape | Ce que tu fais | Où est le code | La question qu'on te posera |
|---|---|---|---|
| **2.3** | Le plancher de contrôle | `src/mesures.py` → `plancher()`, `sens_regle()` | Pourquoi le sens de la règle est-il choisi sur l'apprentissage ? |
| **2.7** | Le tableau d'essais | `src/rapport.py` → `ecrire_ligne_essai()`, `sorties/essais.csv` | Pourquoi le tableau est-il rempli par le code et pas à la main ? |
| **3.3** | L'encodage des catégories | `src/preparation.py` → `_apprendre_var3()` | Quel est le coût mesuré de chaque méthode ? |
| **3.7** | Le modèle linéaire | `src/modeles.py` (famille `lineaire`) | Pourquoi la logistique a-t-elle besoin de la mise à l'échelle ? |
| **3.11** | Les quatre scores | `src/essais.py` → `familles()`, `sorties/familles.csv` | Qu'est-ce qui est identique entre les quatre lignes ? |
| **4.3** | Bouger un paramètre : `feuilles_63` | `src/essais.py` | Pourquoi l'effet attendu n'a-t-il pas eu lieu ? |
| **4.7** | Déplacer le seuil : `seuil_cout_r10` | `src/mesures.py` → `cout()`, `meilleur_seuil()`, `barre_cout()` | Pourquoi l'AUC n'a pas de seuil alors que la décision en a un ? D'où vient le ratio 10 ? |

## Tes carnets

Un carnet par séance, déjà exécuté. Ils **montrent** les résultats ; le calcul vit dans `std/src/`.

- [`S2_P3_plancher_tableau_essais.ipynb`](<S2_P3_plancher_tableau_essais.ipynb>)
- [`S3_P3_encodage_lineaire_quatre_scores.ipynb`](<S3_P3_encodage_lineaire_quatre_scores.ipynb>)
- [`S4_P3_parametre_seuil.ipynb`](<S4_P3_parametre_seuil.ipynb>)


## Rejouer à l'oral

```bash
cd std
python main.py --etape essai --nom <nom_de_l_essai>   # dis ce que tu attends AVANT de voir le chiffre
```
