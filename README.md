# TP Aéroport - Analyse de données de vols

> **Note** : Ce projet est un travail pratique réalisé dans le cadre d'un cours sur l'analyse de données et les bases de données relationnelles.

## Description

Ce projet consiste en l'analyse et la gestion d'une base de données de vols aériens. Il utilise Python, Pandas et SQL pour importer, nettoyer, stocker et analyser des données provenant de différentes sources (Excel, JSON, HTML, PDF).

## Structure du projet

```
tp-aeroport/
├── aeroport.ipynb          # Notebook Jupyter principal avec analyses
├── data/                   # Données sources (Excel, JSON, HTML, PDF)
├── db/                     # Modules de gestion de la base de données
│   ├── base.py            # Configuration de base
│   ├── airports.py        # Gestion des aéroports
│   ├── flights.py         # Gestion des vols
│   ├── airlines.py        # Gestion des compagnies aériennes
│   ├── planes.py          # Gestion des avions
│   ├── weather.py         # Gestion des données météo
│   └── db.sql             # Schéma de la base de données
├── scripts/               # Scripts d'import et de traitement
│   ├── import_all.py      # Script d'import principal
│   └── old/               # Anciens scripts
├── sql/                   # Requêtes SQL
│   └── questions.sql      # Requêtes d'analyse
├── config/                # Configuration
│   └── database.py        # Configuration de la base de données
└── utils/                 # Utilitaires
    └── parsers.py         # Fonctions de parsing

```

## Base de données

Le projet utilise une base de données relationnelle composée de 5 tables principales :

### Tables

1. **airports** - Informations sur les aéroports
   - `faa` (clé primaire) : Code FAA de l'aéroport
   - `name` : Nom de l'aéroport
   - `lat`, `lon` : Coordonnées géographiques
   - `alt` : Altitude
   - `tz` : Fuseau horaire
   - `dst` : Indicateur d'heure d'été
   - `tzone` : Nom du fuseau horaire

2. **airlines** - Compagnies aériennes
   - `carrier` (clé primaire) : Code de la compagnie
   - `name` : Nom de la compagnie

3. **planes** - Informations sur les avions
   - `tailnum` (clé primaire) : Numéro de queue
   - `year` : Année de fabrication
   - `type` : Type d'avion
   - `manufacturer` : Fabricant
   - `model` : Modèle
   - `engines`, `seats`, `speed` : Caractéristiques techniques

4. **flights** - Données de vols
   - Clé primaire composite : `(year, month, day, hour, carrier, flight)`
   - Informations de départ et d'arrivée
   - Retards, distances, temps de vol
   - Clés étrangères vers airlines, planes, airports

5. **weather** - Données météorologiques
   - Température, humidité, vent, précipitations
   - Pression, visibilité
   - Liée aux aéroports d'origine

## Analyses réalisées

Le projet répond à plusieurs questions d'analyse, notamment :

- Nombre d'aéroports, de compagnies, d'avions et de vols
- Aéroports de départ et destinations les plus fréquentés
- Analyse des fuseaux horaires et de l'heure d'été
- Destinations par compagnie et par aéroport d'origine
- Vols vers des destinations spécifiques (Houston, Seattle)
- Destinations exclusives à certaines compagnies
- Filtrage des vols par compagnie (United, American, Delta)

## Technologies utilisées

- **Python 3.x**
- **Pandas** : Manipulation et analyse de données
- **PyPDF2** : Extraction de données depuis PDF
- **SQL** : Requêtes et gestion de base de données
- **Jupyter Notebook** : Environnement d'analyse interactive

## Installation

1. Cloner le dépôt :
```bash
git clone <url-du-repo>
cd tp-aeroport
```

2. Installer les dépendances Python :
```bash
pip install pandas PyPDF2
```

3. Configurer les variables d'environnement :
```bash
cp .env.example .env
# Modifier .env avec vos paramètres de connexion
```

## Utilisation

### Import des données

Exécuter le script d'import principal :
```bash
python scripts/import_all.py
```

### Analyses dans Jupyter

Ouvrir le notebook principal :
```bash
jupyter notebook aeroport.ipynb
```

### Requêtes SQL

Les requêtes d'analyse sont disponibles dans `sql/questions.sql` et peuvent être exécutées directement sur la base de données.

## Données sources

Les données proviennent de différents formats :
- `airports.xlsx` : Liste des aéroports (Excel)
- `flights.xlsx` : Données de vols (Excel)
- `airlines.json` : Compagnies aériennes (JSON)
- `planes.html` : Informations sur les avions (HTML)
- `weather.pdf` : Données météorologiques (PDF)

## Auteurs

Projet réalisé par Tom et Alex dans le cadre d'un cours de gestion et analyse de données.

## Licence

Projet à usage éducatif uniquement.
