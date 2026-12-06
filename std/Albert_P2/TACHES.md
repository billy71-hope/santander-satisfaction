# Tâches — Albert (P2)

Règle du cours : **un code que tu ne sais pas expliquer n'est pas un travail rendu.** Avant l'oral, relis chaque fonction citée ci-dessous et rejoue la commande de chaque essai.

| Étape | Ce que tu fais | Où est le code | La question qu'on te posera |
|---|---|---|---|
| **2.2** | La barre de bruit | `src/essais.py` → `tirages_bruit()`, `src/mesures.py` → `barre_de_bruit()` | Que mesure l'écart-type ? Pourquoi 10 tirages ? Pourquoi la barre est-elle prudente ? |
| **2.6** | Les comparaisons | `src/rapport.py` → `figure_comparaison()` | Pourquoi tout mesurer sur le même contrôle ? |
| **3.2** | La cible change-t-elle d'unité ? | décision écrite dans le carnet | Pourquoi une probabilité, et d'où vient la décision 0/1 ? |
| **3.6** | Prédire une table brute | `src/rapport.py` → `ecrire_soumission()`, `src/preparation.py` → `preparer()` | Que se passe-t-il si une colonne arrive vide ? Si une colonne manque ? |
| **3.10** | Le boosting | `src/modeles.py` (famille `boosting`) | Pourquoi est-ce le meilleur des quatre ? |
| **4.2** | Défaire une décision : `sans_traitement_sentinelles` | `src/essais.py` | Le traitement ne change pas le score : pourquoi le garder ? |
| **4.6** | Changer l'encodage : `var3_frequence` | `src/essais.py`, `src/preparation.py` → `_apprendre_var3()` | Pourquoi l'encodage de var3 ne change-t-il presque rien ? |
| **4.10** | Le modèle retenu | carnet S4 | Combien de barres de bruit entre le modèle retenu, le plancher et le second modèle ? |

## Tes carnets

Un carnet par séance, déjà exécuté. Ils **montrent** les résultats ; le calcul vit dans `std/src/`.

- [`S2_P2_barre_de_bruit_comparaison.ipynb`](<S2_P2_barre_de_bruit_comparaison.ipynb>)
- [`S3_P2_cible_table_brute_boosting.ipynb`](<S3_P2_cible_table_brute_boosting.ipynb>)
- [`S4_P2_qualite_encodage_choix.ipynb`](<S4_P2_qualite_encodage_choix.ipynb>)
- [`seance 2_P2.ipynb`](<seance 2_P2.ipynb>)


## Rejouer à l'oral

```bash
cd std
python main.py --etape essai --nom <nom_de_l_essai>   # dis ce que tu attends AVANT de voir le chiffre
```
