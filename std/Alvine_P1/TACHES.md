# Tâches — Alvine (P1)

Règle du cours : **un code que tu ne sais pas expliquer n'est pas un travail rendu.** Avant l'oral, relis chaque fonction citée ci-dessous et rejoue la commande de chaque essai.

| Étape | Ce que tu fais | Où est le code | La question qu'on te posera |
|---|---|---|---|
| **2.1** | Le découpage | `src/decoupage.py` → `separer()` | Pourquoi stratifier ? Pourquoi 80/20 et pas une validation croisée ? Pourquoi une graine fixe ? |
| **2.5** | Le premier modèle | `src/modeles.py` → `construire()` / `entrainer()` | Quelles variables entrent dans le modèle ? Pourquoi 291 et pas 369 ? |
| **3.1** | Les trous, colonne par colonne | `src/preparation.py` → `_apprendre_sentinelles()`, `journal_trous()` | Que veut dire 9999999999 dans une colonne delta_ ? Pourquoi remplacer var3 par 2 ? |
| **3.5** | Une seule fonction de préparation | `src/preparation.py` → `TRAITEMENTS`, `ajuster()`, `preparer()` | Pourquoi ajuster() et preparer() ne peuvent-ils pas diverger ? |
| **3.9** | La forêt | `src/modeles.py` (famille `foret`) | Pourquoi la forêt fait-elle moins bien que le boosting ? |
| **4.1** | Retirer une variable : `retirer_var15` | `src/essais.py` | Ton attendu était −0,005, tu as obtenu −0,044 : qu'est-ce que ça t'apprend ? |
| **4.5** | Changer de famille : `famille_foret` | `src/essais.py` | Qu'est-ce qui reste constant dans cet essai ? |
| **4.9** | Les segments | `src/donnees.py` → `segments()`, `src/mesures.py` → `par_segment()` | Qui rates-tu le plus, et combien ça coûte ? |

## Tes carnets

Un carnet par séance, déjà exécuté. Ils **montrent** les résultats ; le calcul vit dans `std/src/`.

- [`P1_phase2_decoupage_modele.ipynb`](<P1_phase2_decoupage_modele.ipynb>)
- [`S2_P1_decoupage_premier_modele.ipynb`](<S2_P1_decoupage_premier_modele.ipynb>)
- [`S3_P1_trous_fonction_unique_foret.ipynb`](<S3_P1_trous_fonction_unique_foret.ipynb>)
- [`S4_P1_variable_famille_segments.ipynb`](<S4_P1_variable_famille_segments.ipynb>)

## Rejouer à l'oral

```bash
cd std
python main.py --etape essai --nom <nom_de_l_essai>   # dis ce que tu attends AVANT de voir le chiffre
```
