from fastapi.testclient import TestClient

from src.main import app

client = TestClient(app)


def test_health():
    reponse = client.get("/health")
    assert reponse.status_code == 200
    assert reponse.json() == {"status": "ok"}


def test_groupe_sanguin_invalide():
    reponse = client.post("/donneurs", json={
        "nom": "Awa", "telephone": "771234567",
        "groupe_sanguin": "Z+", "ville": "Dakar", "quartier": "Médina",
    })
    assert reponse.status_code == 422


def test_nombre_de_poches_invalide():
    reponse = client.post("/demandes", json={
        "centre_id": 1, "groupe_sanguin": "O+", "nb_poches": 0,
    })
    assert reponse.status_code == 422