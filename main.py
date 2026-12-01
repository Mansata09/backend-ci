from fastapi import FastAPI

app = FastAPI(
    title="Gestion des donneurs de sang",
    description="API de gestion des donneurs",
    version="1.0.0"
)

@app.get("/")
def accueil():
    return {
        "message": "Bienvenue dans l'API de gestion des donneurs de sang"
    }