
import numpy as np
import pandas as pd


def analyser_donnees(df):
    """Analyse les commandes et calcule les indicateurs demandés."""

    # 1. Calcul du total par commande
    resultat = df.copy()
    resultat["total"] = (
        resultat["quantite"] * resultat["prix_unitaire"]
    )

    # 2. Chiffre d'affaires par département
    par_departement = (
        resultat.dropna(subset=["codeDepartement"])
        .groupby("codeDepartement", as_index=False)
        .agg(
            chiffre_affaires=("total", "sum"),
            nombre_commandes=("reference", "count")
        )
        .sort_values(
            "chiffre_affaires",
            ascending=False
        )
    )

    # 3. Chiffre d'affaires par ville
    par_ville = (
        resultat.groupby("ville", as_index=False)
        .agg(
            chiffre_affaires=("total", "sum"),
            population=("population", "max"),
            nombre_commandes=("reference", "count")
        )
        .sort_values(
            "chiffre_affaires",
            ascending=False
        )
    )

    # Top 5 des villes
    top5_villes = par_ville.head(5).reset_index(drop=True)

    # 4. Calculs avec NumPy
    totaux = resultat["total"].to_numpy(dtype=float)

    if len(totaux) > 0:
        moyenne = float(np.mean(totaux))
        ecart_type = float(np.std(totaux))
        commandes_au_dessus = int(np.sum(totaux > moyenne))
    else:
        moyenne = 0.0
        ecart_type = 0.0
        commandes_au_dessus = 0

    statistiques = {
        "panier_moyen": round(moyenne, 2),
        "ecart_type": round(ecart_type, 2),
        "commandes_au_dessus_moyenne": commandes_au_dessus,
        "chiffre_affaires_total": round(
            float(resultat["total"].sum()), 2
        )
    }

    return {
        "donnees": resultat,
        "par_departement": par_departement,
        "top5_villes": top5_villes,
        "statistiques": statistiques
    }


if __name__ == "__main__":
    print("Module analyse.py prêt.")
