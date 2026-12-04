# Analyse de Commandes E-commerce — Projet Python (Sujet 1)

Application Python modulaire permettant de nettoyer un jeu de données brut (`1_commandes.csv`), d'enrichir les codes postaux via l'API publique de l'État (`geo.api.gouv.fr`), d'effectuer des analyses statistiques avec `pandas` et `NumPy`, et de générer trois sorties conformes (`rapport.csv`, `rapport.json` et bilan console).

## Architecture du projet

- `main.py` : Point d'entrée unique et affichage console
- `1_commandes.csv` : Jeu de données brut fourni
- `requirements.txt` : Dépendances Python figées
- `README.md` : Documentation et analyse métier
- `.gitignore` : Fichiers exclus du suivi Git
- `traitement/` : Package regroupant `lecture.py`, `enrichissement.py`, `analyse.py` et `export.py`

## Installation et exécution

1. Cloner le dépôt : `git clone [https://github.com/yasserjinani7-tech/Projet_PYTHON.git](https://github.com/yasserjinani7-tech/Projet_PYTHON.git) && cd Projet_PYTHON`
2. Créer et activer l'environnement virtuel : `python3 -m venv .venv && source .venv/bin/activate`
3. Installer les dépendances : `pip install -r requirements.txt`
4. Lancer le programme : `python main.py` (génère automatiquement `rapport.csv` et `rapport.json` et affiche le bilan complet dans le terminal).

## Résultats principaux et analyse métier

### Bilan du nettoyage et de l'enrichissement
- **Lignes lues :** 302
- **Lignes retenues :** 280 (Taux de rejet global : 7,28 %)
- **Détail des rejets :** 6 champs vides, 4 codes postaux invalides, 5 valeurs illisibles ou aberrantes et 7 doublons.
- **Appels API distincts :** 40 requêtes uniques effectuées sur `geo.api.gouv.fr` grâce au cache par dictionnaire (au lieu de 280 appels).
- **Indicateurs NumPy :** Panier moyen de **134,34 €** (écart-type : **147,22 €**), avec **88** commandes strictement supérieures à la moyenne.

### Question du sujet : Le chiffre d'affaires est-il proportionnel à la population ?

D'après le classement des **5 villes générant le plus gros chiffre d'affaires** :

| Rang | Ville | Code postal | Commandes | Chiffre d'affaires | Population (API) |
| :--- | :--- | :--- | :---: | :---: | :---: |
| **1** | **Angers** | `49000` | 14 | **2 385,10 €** | *[À compléter après exécution]* |
| **2** | **Besançon** | `25000` | 11 | **2 114,80 €** | *[À compléter après exécution]* |
| **3** | **Nice** | `06000` | 8 | **1 772,20 €** | *[À compléter après exécution]* |
| **4** | **Nancy** | `54000` | 7 | **1 676,50 €** | *[À compléter après exécution]* |
| **5** | **Tours** | `37000` | 9 | **1 506,00 €** | *[À compléter après exécution]* |

**Conclusion :** **Non, le chiffre d'affaires n'est pas proportionnel à la population.** Angers (2 385,10 €) et Besançon (2 114,80 €) arrivent en tête devant Nice (1 772,20 €), pourtant nettement plus peuplée, et devant des métropoles majeures comme Toulouse (1 186,10 €) ou Bordeaux (1 140,70 €) qui n'entrent pas dans le Top 5. Le chiffre d'affaires dépend davantage du volume local de commandes (14 à Angers, 11 à Besançon) et du panier moyen par commande que de la taille démographique de la commune.
