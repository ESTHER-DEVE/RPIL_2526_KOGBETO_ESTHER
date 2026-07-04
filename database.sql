-- Script SQL de référence (MySQL / PostgreSQL)
-- Utile si vous préférez créer la base manuellement plutôt que
-- de laisser SQLAlchemy le faire automatiquement (db.create_all()).

CREATE TABLE IF NOT EXISTS mentors (
    id SERIAL PRIMARY KEY,                 -- MySQL : remplacer par "id INT AUTO_INCREMENT PRIMARY KEY"
    nom VARCHAR(100) NOT NULL,
    matieres VARCHAR(255) NOT NULL,
    disponibilites VARCHAR(255) NOT NULL,
    filiere VARCHAR(100),
    format_mentorat VARCHAR(50)
);

INSERT INTO mentors (nom, matieres, disponibilites, filiere, format_mentorat) VALUES
('Dr. Akpovi Jean', 'Python, Algorithmique, Bases de données', 'Lundi 14:00-16:00;Mercredi 10:00-12:00', 'Informatique', 'en ligne'),
('Mme Chabi Rosine', 'Mathématiques, Statistiques, Python', 'Mardi 09:00-11:00;Jeudi 15:00-17:00', 'IA', 'les deux'),
('M. Toko Serge', 'Réseaux, Sécurité, Linux', 'Vendredi 13:00-15:00;Lundi 08:00-10:00', 'SE&IoT', 'présentiel');
