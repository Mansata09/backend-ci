CREATE TABLE centres (
    id SERIAL PRIMARY KEY,
    nom VARCHAR(100) NOT NULL,
    type TEXT NOT NULL DEFAULT 'centre_transfusion'
        CHECK (type IN ('centre_transfusion', 'hopital', 'poste_sante')),
    ville VARCHAR(50) NOT NULL,
    quartier TEXT NOT NULL,
    adresse TEXT,
    horaires TEXT,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION
);

CREATE TABLE donneurs (
    id SERIAL PRIMARY KEY,
    nom VARCHAR(100) NOT NULL,
    telephone VARCHAR(20) NOT NULL UNIQUE,
    groupe_sanguin VARCHAR(3) NOT NULL
        CHECK (groupe_sanguin IN ('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-')),
    ville VARCHAR(50) NOT NULL,
    quartier TEXT NOT NULL,
    date_dernier_don DATE,
    nb_dons INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE demandes (
    id SERIAL PRIMARY KEY,
    centre_id INTEGER NOT NULL REFERENCES centres(id) ON DELETE CASCADE,
    groupe_sanguin VARCHAR(3) NOT NULL
        CHECK (groupe_sanguin IN ('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-')),
    nb_poches INTEGER NOT NULL CHECK (nb_poches > 0),
    urgence TEXT NOT NULL DEFAULT 'normale'
        CHECK (urgence IN ('normale', 'urgente', 'critique')),
    statut TEXT NOT NULL DEFAULT 'ouverte'
        CHECK (statut IN ('ouverte', 'satisfaite', 'annulee')),
    date_demande TIMESTAMP NOT NULL DEFAULT NOW()
);