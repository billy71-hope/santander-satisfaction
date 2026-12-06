# Tâches — Yoann (P4)

Règle du cours : **un code que tu ne sais pas expliquer n'est pas un travail rendu.** Avant l'oral, relis chaque fonction citée ci-dessous et rejoue la commande de chaque essai.

| Étape | Ce que tu fais | Où est le code | La question qu'on te posera |
|---|---|---|---|
| **2.4** | L'étanchéité | `src/preparation.py` → `ajuster()`, `liste_traitements()` | Montre-moi qu'aucun traitement n'a vu le contrôle. Que serait une fuite ici ? |
| **3.4** | La mise à l'échelle | `src/modeles.py` → `BESOIN_ECHELLE`, `src/preparation.py` → `_apprendre_echelle()` | Pourquoi la mise à l'échelle ne change-t-elle rien pour un arbre ? |
| **3.8** | L'arbre seul | `src/modeles.py` (famille `arbre`) | Pourquoi une profondeur 6 et 50 clients minimum par feuille ? |
| **4.4** | Bouger un second paramètre : `feuilles_min_200` | `src/essais.py` | +0,003 : pourquoi ne pas l'adopter ? |
| **4.8** | Un essai qui n'apporte rien : `retirer_quasi_constantes` | `src/essais.py` | Que t'apprend un essai « dans le bruit » ? |

## Tes carnets

Un carnet par séance, déjà exécuté. Ils **montrent** les résultats ; le calcul vit dans `std/src/`.

- [`S2_P4_etancheite.ipynb`](<S2_P4_etancheite.ipynb>)
- [`S3_P4_echelle_arbre.ipynb`](<S3_P4_echelle_arbre.ipynb>)
- [`S4_P4_second_parametre_essai_nul.ipynb`](<S4_P4_second_parametre_essai_nul.ipynb>)


## Rejouer à l'oral

```bash
cd std
python main.py --etape essai --nom <nom_de_l_essai>   # dis ce que tu attends AVANT de voir le chiffre
```
