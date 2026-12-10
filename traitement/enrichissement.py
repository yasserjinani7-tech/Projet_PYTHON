
import requests
import pandas as pd
import unicodedata


def normaliser_nom(nom):
    """Normaliser le nom d'une ville."""

    if pd.isna(nom):
        return ""

    nom = str(nom).strip().upper()

    nom = unicodedata.normalize("NFD", nom)

    nom = "".join(
        caractere for caractere in nom
        if unicodedata.category(caractere) != "Mn"
    )

    return nom


def recuperer_infos_api(code_postal):
    """Récupérer les informations géographiques depuis l'API."""

    url = "https://geo.api.gouv.fr/communes"

    params = {
        "codePostal": code_postal,
        "fields": "nom,codeDepartement,population"
    }

    try:
        reponse = requests.get(
            url,
            params=params,
            timeout=5
        )

        if reponse.status_code == 200:

            donnees = reponse.json()

            if isinstance(donnees, list) and len(donnees) > 0:
                return donnees

        return None

    except requests.RequestException:
        return None

    except ValueError:
        return None


def enrichir_donnees(df_propre):
    """Ajouter le département et la population au DataFrame."""

    df_enrichi = df_propre.copy()

    # Création du cache
    cache = {}

    nb_appels_api = 0

    # Récupération des codes postaux uniques
    codes_postaux = df_enrichi["code_postal"].dropna().unique()

    # Appel API une seule fois par code postal
    for cp in codes_postaux:

        cp = str(cp).strip()

        if cp not in cache:

            cache[cp] = recuperer_infos_api(cp)

            nb_appels_api += 1

    # Préparation des nouvelles colonnes
    departements = []
    populations = []

    # Enrichissement de chaque commande
    for _, ligne in df_enrichi.iterrows():

        cp = str(ligne["code_postal"]).strip()

        ville = normaliser_nom(ligne["ville"])

        communes = cache.get(cp)

        commune_trouvee = None

        if communes:

            for commune in communes:

                nom_api = normaliser_nom(commune.get("nom", ""))

                if nom_api == ville:

                    commune_trouvee = commune
                    break

            # Si une seule commune existe pour ce code postal
            if commune_trouvee is None and len(communes) == 1:
                commune_trouvee = communes[0]

        if commune_trouvee:

            departements.append(
                commune_trouvee.get("codeDepartement")
            )

            populations.append(
                commune_trouvee.get("population")
            )

        else:

            departements.append(None)
            populations.append(None)

    # Ajout des colonnes au DataFrame
    df_enrichi["codeDepartement"] = departements

    df_enrichi["population"] = populations

    return df_enrichi, nb_appels_api
