import os
from typing import Literal, Optional

import psycopg
from fastapi import FastAPI, HTTPException
from psycopg.rows import dict_row
from pydantic import BaseModel, Field

app = FastAPI(title="API Don de sang")

GroupeSanguin = Literal["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]


def get_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "dondesang"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "secret"),
        row_factory=dict_row,
    )


class CentreIn(BaseModel):
    nom: str
    type: Literal["centre_transfusion", "hopital", "poste_sante"] = "centre_transfusion"
    ville: str
    quartier: str
    adresse: Optional[str] = None
    horaires: Optional[str] = None


class DonneurIn(BaseModel):
    nom: str
    telephone: str
    groupe_sanguin: GroupeSanguin
    ville: str
    quartier: str


class DemandeIn(BaseModel):
    centre_id: int
    groupe_sanguin: GroupeSanguin
    nb_poches: int = Field(gt=0)
    urgence: Literal["normale", "urgente", "critique"] = "normale"


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/centres", status_code=201)
def creer_centre(centre: CentreIn):
    with get_connection() as conn:
        cur = conn.execute(
            """INSERT INTO centres (nom, type, ville, quartier, adresse, horaires)
               VALUES (%s, %s, %s, %s, %s, %s) RETURNING *""",
            (centre.nom, centre.type, centre.ville, centre.quartier,
             centre.adresse, centre.horaires),
        )
        return cur.fetchone()


@app.get("/centres")
def lister_centres(ville: Optional[str] = None):
    with get_connection() as conn:
        if ville:
            cur = conn.execute("SELECT * FROM centres WHERE ville = %s ORDER BY nom", (ville,))
        else:
            cur = conn.execute("SELECT * FROM centres ORDER BY nom")
        return cur.fetchall()


@app.post("/donneurs", status_code=201)
def inscrire_donneur(donneur: DonneurIn):
    try:
        with get_connection() as conn:
            cur = conn.execute(
                """INSERT INTO donneurs (nom, telephone, groupe_sanguin, ville, quartier)
                   VALUES (%s, %s, %s, %s, %s) RETURNING *""",
                (donneur.nom, donneur.telephone, donneur.groupe_sanguin,
                 donneur.ville, donneur.quartier),
            )
            return cur.fetchone()
    except psycopg.errors.UniqueViolation:
        raise HTTPException(status_code=409, detail="Ce numéro est déjà inscrit")


@app.get("/donneurs")
def lister_donneurs(groupe_sanguin: Optional[GroupeSanguin] = None, ville: Optional[str] = None):
    conditions, params = [], []
    if groupe_sanguin:
        conditions.append("groupe_sanguin = %s")
        params.append(groupe_sanguin)
    if ville:
        conditions.append("ville = %s")
        params.append(ville)
    requete = "SELECT * FROM donneurs"
    if conditions:
        requete += " WHERE " + " AND ".join(conditions)
    with get_connection() as conn:
        return conn.execute(requete + " ORDER BY nom", params).fetchall()


@app.post("/demandes", status_code=201)
def creer_demande(demande: DemandeIn):
    try:
        with get_connection() as conn:
            cur = conn.execute(
                """INSERT INTO demandes (centre_id, groupe_sanguin, nb_poches, urgence)
                   VALUES (%s, %s, %s, %s) RETURNING *""",
                (demande.centre_id, demande.groupe_sanguin, demande.nb_poches, demande.urgence),
            )
            return cur.fetchone()
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(status_code=404, detail="Centre introuvable")


@app.get("/demandes")
def lister_demandes():
    with get_connection() as conn:
        cur = conn.execute(
            """SELECT d.*, c.nom AS centre_nom, c.ville, c.quartier
               FROM demandes d JOIN centres c ON c.id = d.centre_id
               WHERE d.statut = 'ouverte'
               ORDER BY d.date_demande DESC"""
        )
        return cur.fetchall()