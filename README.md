# IFRI_MentorLink (version rattrapage)

Application web simple de mise en relation mentoré/mentor, sans authentification.

## Structure du projet

```
IFRI_MentorLink/
├── app.py                # Backend Flask + algorithme de matching
├── database.sql          # Script SQL de référence (MySQL/PostgreSQL)
├── requirements.txt
├── templates/
│   └── index.html        # Page unique (formulaire + résultats)
└── static/
    ├── css/style.css
    └── js/script.js      # Appel AJAX vers /api/search
```

## Installation

```bash
python -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt
```

## Base de données

Par défaut, l'application utilise **SQLite** (aucune installation nécessaire,
un fichier `mentorlink.db` est créé automatiquement) — pratique pour tester
rapidement le fonctionnement du matching.

Pour respecter la consigne (MySQL ou PostgreSQL), configurez la variable
d'environnement `DATABASE_URL` avant de lancer l'app :

**MySQL** (installer `pip install pymysql`) :
```bash
export DATABASE_URL="mysql+pymysql://utilisateur:motdepasse@localhost/mentorlink"
```

**PostgreSQL** (installer `pip install psycopg2-binary`) :
```bash
export DATABASE_URL="postgresql+psycopg2://utilisateur:motdepasse@localhost/mentorlink"
```

Créez d'abord la base vide côté serveur (`CREATE DATABASE mentorlink;`),
Flask-SQLAlchemy créera ensuite les tables automatiquement au premier lancement
(ou utilisez `database.sql` pour le faire manuellement).

## Lancer l'application

```bash
python app.py
```

Puis ouvrez : http://127.0.0.1:5000

Au premier lancement, 3 mentors de démonstration sont insérés automatiquement.

## Fonctionnement du matching

- **Compétences** : au moins une matière en commun entre la recherche et le mentor.
- **Horaire** : l'heure souhaitée doit tomber dans un créneau du mentor
  avec une tolérance de **±1 heure**.
- **Score de compatibilité** (sur 100) :
  - 70 points × (nombre de matières en commun / nombre de matières demandées)
  - + 30 points si l'horaire correspond
- **Filière** : filtre optionnel, appliqué seulement si l'utilisateur la renseigne.

## Notes pour la soutenance

- Le code est volontairement simple et commenté pour faciliter l'explication.
- Le fichier `app.py` contient tout le backend (modèle, matching, routes) dans un seul fichier pour rester lisible dans le contexte du rattrapage.
- Pensez à ajuster les mentors de démo (`init_db()` dans `app.py`) si vous voulez des données différentes.
