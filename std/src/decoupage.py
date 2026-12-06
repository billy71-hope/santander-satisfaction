"""Séparer apprentissage et contrôle (étape 2.1).

Protocole : un seul découpage, 80 / 20, STRATIFIÉ sur la cible (3,96 % de mécontents :
sans stratification, le contrôle pourrait en contenir sensiblement plus ou moins),
graine fixe 42, fait AVANT toute préparation. Les lignes ne sont pas datées :
aucun découpage temporel n'est possible ni nécessaire.
"""
from sklearn.model_selection import train_test_split

import config


def separer(table, graine=config.GRAINE_DECOUPAGE, part_controle=config.PART_CONTROLE):
    """Renvoie (apprentissage, controle), deux tables brutes, index remis à zéro."""
    apprentissage, controle = train_test_split(
        table,
        test_size=part_controle,
        stratify=table[config.CIBLE],
        random_state=graine,
    )
    return apprentissage.reset_index(drop=True), controle.reset_index(drop=True)
