"""Export des données enrichies et du bilan d'analyse en CSV et JSON."""

import json
from pathlib import Path
import pandas as pd


def exporter_resultats(
    df_enrichi: pd.DataFrame,
    bilan: dict,
    dossier_sortie: str | Path = "output",
) -> dict[str, Path]:
    """Exporte le DataFrame enrichi en CSV et le bilan complet en JSON."""
    dossier = Path(dossier_sortie)
    dossier.mkdir(parents=True, exist_ok=True)

    chemin_csv = dossier / "commandes_enrichies.csv"
    chemin_json = dossier / "bilan_analyse.json"

    resultats = bilan.get("resultats", {})
    df_a_exporter = resultats.get("donnees", df_enrichi)
    df_a_exporter.to_csv(chemin_csv, index=False, encoding="utf-8")

    top5_df = resultats.get("top5_villes")
    par_dept_df = resultats.get("par_departement")

    bilan_serialisable = {
        "source": bilan.get("source"),
        "lignes_lues": bilan.get("lignes_lues"),
        "lignes_retenues": bilan.get("lignes_retenues"),
        "rejets": bilan.get("rejets"),
        "appels_api": bilan.get("appels_api"),
        "statistiques": resultats.get("statistiques", {}),
        "top5_villes": top5_df.to_dict(orient="records") if isinstance(top5_df, pd.DataFrame) else [],
        "par_departement": par_dept_df.to_dict(orient="records") if isinstance(par_dept_df, pd.DataFrame) else [],
    }

    with chemin_json.open("w", encoding="utf-8") as f:
        json.dump(bilan_serialisable, f, ensure_ascii=False, indent=2)

    return {"csv": chemin_csv, "json": chemin_json}
