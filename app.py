"""
IFRI_MentorLink - Version simplifiée (Rattrapage Projet intégrateur)
---------------------------------------------------------------------
Backend Flask + SQLAlchemy.
Par défaut utilise SQLite (mentorlink.db) pour un démarrage rapide,
mais peut être basculé vers MySQL ou PostgreSQL via la variable
d'environnement DATABASE_URL (voir README.md).
"""

from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)

# ---------------------------------------------------------------------------
# Configuration de la base de données
# ---------------------------------------------------------------------------
# SQLite par défaut (fichier local, aucune installation requise).
# Pour MySQL :      export DATABASE_URL="mysql+pymysql://user:password@localhost/mentorlink"
# Pour PostgreSQL : export DATABASE_URL="postgresql+psycopg2://user:password@localhost/mentorlink"
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///mentorlink.db")
app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URL
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# ---------------------------------------------------------------------------
# Modèle
# ---------------------------------------------------------------------------
class Mentor(db.Model):
    __tablename__ = "mentors"

    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    matieres = db.Column(db.String(255), nullable=False)          # ex: "Python, Algorithmique"
    disponibilites = db.Column(db.String(255), nullable=False)    # ex: "Lundi 14:00-16:00;Mercredi 10:00-12:00"
    filiere = db.Column(db.String(100))
    format_mentorat = db.Column(db.String(50))                    # présentiel / en ligne / les deux

    def to_dict(self):
        return {
            "id": self.id,
            "nom": self.nom,
            "matieres": [m.strip() for m in self.matieres.split(",")],
            "disponibilites": self.disponibilites,
            "filiere": self.filiere,
            "format_mentorat": self.format_mentorat,
        }


# ---------------------------------------------------------------------------
# Algorithme de matching
# ---------------------------------------------------------------------------
def parse_heure(heure_str):
    """Convertit 'HH:MM' en minutes depuis minuit. Retourne None si invalide."""
    try:
        t = datetime.strptime(heure_str.strip(), "%H:%M")
        return t.hour * 60 + t.minute
    except (ValueError, AttributeError):
        return None


def horaire_compatible(heure_demandee, disponibilites_str, tolerance_minutes=60):
    """
    Vérifie si heure_demandee (HH:MM) tombe dans un créneau du mentor,
    avec une tolérance de ±1h (60 min par défaut).
    disponibilites_str format : "Lundi 14:00-16:00;Mercredi 10:00-12:00"
    Retourne (bool_compatible, creneau_texte_ou_None)
    """
    demandee_min = parse_heure(heure_demandee)
    if demandee_min is None:
        return False, None

    for slot in disponibilites_str.split(";"):
        slot = slot.strip()
        if not slot or " " not in slot or "-" not in slot:
            continue

        _, plage = slot.split(" ", 1)
        if "-" not in plage:
            continue

        debut_str, fin_str = plage.split("-")
        debut = parse_heure(debut_str)
        fin = parse_heure(fin_str)
        if debut is None or fin is None:
            continue

        if (debut - tolerance_minutes) <= demandee_min <= (fin + tolerance_minutes):
            return True, slot

    return False, None


def calculer_score(matieres_communes, nb_matieres_demandees, horaire_ok):
    """
    Score simple sur 100 :
    - 70 points répartis selon la proportion de matières demandées trouvées
    - 30 points si l'horaire correspond
    """
    score_matieres = (len(matieres_communes) / nb_matieres_demandees) * 70 if nb_matieres_demandees else 0
    score_horaire = 30 if horaire_ok else 0
    return round(score_matieres + score_horaire, 1)


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/search", methods=["POST"])
def search():
    data = request.get_json(silent=True) or {}

    matieres_recherchees = [m.strip().lower() for m in data.get("matieres", "").split(",") if m.strip()]
    heure_souhaitee = (data.get("heure") or "").strip()
    filiere_recherchee = (data.get("filiere") or "").strip().lower()

    if not matieres_recherchees or not heure_souhaitee:
        return jsonify({"error": "Veuillez indiquer au moins une matière et une heure souhaitée."}), 400

    resultats = []
    for mentor in Mentor.query.all():
        matieres_mentor = [m.strip().lower() for m in mentor.matieres.split(",")]
        matieres_communes = [m for m in matieres_recherchees if m in matieres_mentor]

        if not matieres_communes:
            continue  # au moins une matière en commun est requise

        if filiere_recherchee and mentor.filiere and filiere_recherchee != mentor.filiere.lower():
            continue  # filière précisée et différente -> on ignore

        horaire_ok, creneau = horaire_compatible(heure_souhaitee, mentor.disponibilites)
        if not horaire_ok:
            continue

        resultats.append({
            "nom": mentor.nom,
            "matieres_communes": [m.title() for m in matieres_communes],
            "disponibilites": mentor.disponibilites,
            "creneau_correspondant": creneau,
            "format_mentorat": mentor.format_mentorat,
            "filiere": mentor.filiere,
            "score": calculer_score(matieres_communes, len(matieres_recherchees), horaire_ok),
        })

    resultats.sort(key=lambda r: r["score"], reverse=True)
    return jsonify({"resultats": resultats, "nombre": len(resultats)})


# ---------------------------------------------------------------------------
# Initialisation de la base (créée + mentors de démo) au démarrage
# ---------------------------------------------------------------------------
def init_db():
    db.create_all()
    if Mentor.query.count() == 0:
        mentors_demo = [
            Mentor(
                nom="Dr. Akpovi Jean",
                matieres="Python, Algorithmique, Bases de données",
                disponibilites="Lundi 14:00-16:00;Mercredi 10:00-12:00",
                filiere="Informatique",
                format_mentorat="en ligne",
            ),
            Mentor(
                nom="Mme Chabi Rosine",
                matieres="Mathématiques, Statistiques, Python",
                disponibilites="Mardi 09:00-11:00;Jeudi 15:00-17:00",
                filiere="IA",
                format_mentorat="les deux",
            ),
            Mentor(
                nom="M. Toko Serge",
                matieres="Réseaux, Sécurité, Linux",
                disponibilites="Vendredi 13:00-15:00;Lundi 08:00-10:00",
                filiere="SE&IoT",
                format_mentorat="présentiel",
            ),
        ]
        db.session.add_all(mentors_demo)
        db.session.commit()
        print("✅ Base de données initialisée avec 3 mentors de démo.")


if __name__ == "__main__":
    with app.app_context():
        init_db()
    app.run(debug=True)
