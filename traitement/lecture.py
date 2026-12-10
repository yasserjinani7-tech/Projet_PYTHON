"""Chargement, exploration et nettoyage des commandes e-commerce.

Responsabilité : Mahmoud Zekri — Data Cleaning
Le module ne fait aucun affichage : il retourne les données et les statistiques.
"""

from pathlib import Path
from typing import Any

import pandas as pd


COLONNES_OBLIGATOIRES = [
    "reference",
    "code_postal",
    "quantite",
    "prix_unitaire",
]


def lire_et_nettoyer(chemin: str | Path = "1_commandes.csv"):
    """Lit le CSV, applique les validations dans l'ordre demandé et retourne :

    (df_propre, stats_lecture)

    stats_lecture contient notamment :
      - lignes_lues : nombre de lignes lues dans le CSV
      - lignes_retenues : nombre de lignes après nettoyage
      - rejets : compte des lignes rejetées par motif
      - exploration : dimensions, types et valeurs manquantes initiales
    """
    chemin = Path(chemin)

    # Lecture : le code postal doit impérativement rester une chaîne.
    df = pd.read_csv(chemin, dtype={"code_postal": str})
    lignes_lues = len(df)

    colonnes_manquantes = [
        colonne for colonne in COLONNES_OBLIGATOIRES
        if colonne not in df.columns
    ]
    if colonnes_manquantes:
        raise ValueError(
            "Colonnes obligatoires absentes du CSV : "
            + ", ".join(colonnes_manquantes)
        )

    # Exploration initiale, avant toute modification.
    exploration = {
        "dimensions": df.shape,
        "types": df.dtypes.astype(str).to_dict(),
        "valeurs_manquantes": df.isna().sum().to_dict(),
    }

    # Copie de travail pour ne pas modifier la lecture initiale.
    df = df.copy()

    # 1. Normalisation du texte avant les tests de validation/doublon.
    colonnes_texte = df.select_dtypes(include=["object", "string"]).columns
    for colonne in colonnes_texte:
        df[colonne] = df[colonne].map(
            lambda valeur: valeur.strip() if isinstance(valeur, str) else valeur
        )

    df["reference"] = df["reference"].str.upper()
    if "ville" in df.columns:
        df["ville"] = df["ville"].str.title()

    rejets = {
        "champ_vide": 0,
        "code_postal": 0,
        "valeur_invalide": 0,
        "doublon": 0,
    }

    # 2. Champs obligatoires vides (NaN ou chaîne vide).
    masque_vide = pd.Series(False, index=df.index)
    for colonne in COLONNES_OBLIGATOIRES:
        valeurs = df[colonne]
        masque_vide |= valeurs.isna()
        if pd.api.types.is_object_dtype(valeurs) or pd.api.types.is_string_dtype(valeurs):
            masque_vide |= valeurs.eq("")

    rejets["champ_vide"] = int(masque_vide.sum())
    df = df.loc[~masque_vide].copy()

    # 3. Code postal : exactement cinq chiffres, sans conversion en entier.
    masque_cp_invalide = ~df["code_postal"].map(
        lambda cp: isinstance(cp, str) and len(cp) == 5 and cp.isdigit()
    )
    rejets["code_postal"] = int(masque_cp_invalide.sum())
    df = df.loc[~masque_cp_invalide].copy()

    # 4. Quantité et prix : conversion numérique, puis rejet des valeurs
    # illisibles, nulles ou négatives.
    df["quantite"] = pd.to_numeric(df["quantite"], errors="coerce")
    df["prix_unitaire"] = pd.to_numeric(df["prix_unitaire"], errors="coerce")

    masque_valeur_invalide = (
        df["quantite"].isna()
        | df["prix_unitaire"].isna()
        | (df["quantite"] <= 0)
        | (df["prix_unitaire"] <= 0)
    )
    rejets["valeur_invalide"] = int(masque_valeur_invalide.sum())
    df = df.loc[~masque_valeur_invalide].copy()

    # 5. Doublons : garder la première occurrence de chaque référence.
    masque_doublon = df["reference"].duplicated(keep="first")
    rejets["doublon"] = int(masque_doublon.sum())
    df = df.loc[~masque_doublon].copy()

    stats_lecture: dict[str, Any] = {
        "lignes_lues": lignes_lues,
        "lignes_retenues": len(df),
        "rejets": rejets,
        "exploration": exploration,
    }

    return df.reset_index(drop=True), stats_lecture


# Alias pratique si le reste du projet utilise un nom de fonction différent.
def charger_et_nettoyer(chemin: str | Path = "1_commandes.csv"):
    """Alias de lire_et_nettoyer."""
    return lire_et_nettoyer(chemin)


if __name__ == "__main__":
    # Test indépendant du module ; aucun print n'est exécuté lors d'un import.
    donnees, statistiques = lire_et_nettoyer()
    print(f"Lignes lues : {statistiques['lignes_lues']}")
    print(f"Lignes retenues : {statistiques['lignes_retenues']}")
    print(f"Rejets : {statistiques['rejets']}")
    print(f"Dimensions initiales : {statistiques['exploration']['dimensions']}")
