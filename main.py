from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from psycopg2.extras import RealDictCursor
import psycopg2
from dotenv import load_dotenv
import os

# Charger les variables d'environnement
load_dotenv()

# Lire les valeurs du .env
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

# Initialiser l'application FastAPI
app = FastAPI(title=os.getenv("APP_TITLE", "API Gestion Flottes"))

# Connexion PostgreSQL
def get_db_connection():
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD
        )
        return conn
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur de connexion DB : {str(e)}")

# Modèles Pydantic
class Machine(BaseModel):
    nom: str
    type: str
    statut: str = "active"

class Produit(BaseModel):
    nom: str
    quantite: int
    machine_id: int

# ==== ROUTES ====

@app.get("/machines")
def get_machines():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT * FROM machines")
    machines = cur.fetchall()
    cur.close()
    conn.close()
    return machines

@app.post("/machines")
def add_machine(machine: Machine):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO machines (nom, type, statut) VALUES (%s, %s, %s) RETURNING id",
        (machine.nom, machine.type, machine.statut)
    )
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return {"id": new_id, "message": "Machine ajoutée avec succès"}

@app.get("/produits")
def get_produits():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT * FROM produits")
    produits = cur.fetchall()
    cur.close()
    conn.close()
    return produits

@app.post("/produits")
def add_produit(produit: Produit):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO produits (nom, quantite, machine_id) VALUES (%s, %s, %s) RETURNING id",
        (produit.nom, produit.quantite, produit.machine_id)
    )
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return {"id": new_id, "message": "Produit ajouté avec succès"}

# venv\Scripts\Activate.ps1   