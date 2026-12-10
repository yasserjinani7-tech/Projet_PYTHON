"""
Point d'entrée principal du projet d'analyse des commandes e-commerce.
Orchestre la lecture, le nettoyage, l'enrichissement API, l'analyse et l'export.
"""

import pandas as pd
from traitement.lecture import charger_et_nettoyer
from traitement.enrichissement import enrichir_donnees
from traitement.analyse import analyser_donnees
from traitement.export import exporter_resultats


def afficher_bilan_console(bilan: dict) -> None:
    """Affiche le rapport complet des opérations dans la console."""
    lignes_lues = bilan["lignes_lues"]
    lignes_retenues = bilan["lignes_retenues"]
    rejets = bilan["rejets"]
    total_rejets = sum(rejets.values())
    taux_rejet = (total_rejets / lignes_lues * 100) if lignes_lues > 0 else 0.0

    print("=" * 60)
    print("BILAN DU TRAITEMENT - COMMANDES E-COMMERCE")
    print("=" * 60)
    print(f"Fichier source   : {bilan['source']}")
    print(f"Lignes lues      : {lignes_lues}")
    print(f"Lignes retenues  : {lignes_retenues}")
    print(f"Lignes rejetées  : {total_rejets} (Taux de rejet : {taux_rejet:.2f} %)")
    print("-" * 60)
    print("Détail des rejets par motif :")
    for motif, compte in rejets.items():
        print(f"  - {motif:<18} : {compte}")
    print("-" * 60)
    print(f"Appels API distincts effectués : {bilan['appels_api']}")
    print("=" * 60)

    resultats = bilan["resultats"]
    stats_np = resultats.get("statistiques", {})
    if stats_np:
        print("\nINDICATEURS GLOBAUX (NumPy) :")
        print(f"  - Chiffre d'affaires total  : {stats_np.get('chiffre_affaires_total', 0):.2f} €")
        print(f"  - Panier moyen              : {stats_np.get('panier_moyen', 0):.2f} €")
        print(f"  - Écart-type                : {stats_np.get('ecart_type', 0):.2f} €")
        print(f"  - Commandes > panier moyen  : {stats_np.get('commandes_au_dessus_moyenne', 0)}")

    top_villes = resultats.get("top5_villes")
    if isinstance(top_villes, pd.DataFrame) and not top_villes.empty:
        print("\nCLASSEMENT TOP 5 DES VILLES PAR CHIFFRE D'AFFAIRES :")
        print(f"{'Rang':<6} {'Ville':<20} {'CA Total (€)':<15} {'Population':<12}")
        print("-" * 55)
        for idx, row in enumerate(top_villes.itertuples(index=False), start=1):
            nom = getattr(row, "ville", "Inconnue")
            ca = getattr(row, "chiffre_affaires", 0.0)
            pop = getattr(row, "population", None)
            pop_str = str(int(pop)) if pd.notna(pop) else "N/A"
            print(f"{idx:<6} {nom:<20} {ca:<15.2f} {pop_str:<12}")
    print("=" * 60)


def main() -> None:
    fichier_source = "1_commandes.csv"

    df_propre, stats_lecture = charger_et_nettoyer(fichier_source)
    df_enrichi, nb_appels_api = enrichir_donnees(df_propre)
    resultats_analyse = analyser_donnees(df_enrichi)

    bilan_complet = {
        "source": fichier_source,
        "lignes_lues": stats_lecture["lignes_lues"],
        "lignes_retenues": stats_lecture["lignes_retenues"],
        "rejets": stats_lecture["rejets"],
        "appels_api": nb_appels_api,
        "resultats": resultats_analyse,
    }

    fichiers = exporter_resultats(df_enrichi, bilan_complet)
    afficher_bilan_console(bilan_complet)
    print(f"Exports générés : {fichiers['csv']} et {fichiers['json']}")


if __name__ == "__main__":
    main()
