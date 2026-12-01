from fastapi.testclient import TestClient

from src.api import app

client = TestClient(app)
ABONNE = {"anciennete_mois": 3, "recharge_mensuelle_fcfa": 1500, "appels_service_client": 5,
          "jours_inactifs": 25, "data_go_mois": 0.5, "nb_offres_souscrites": 1}


def test_sante():
    r = client.get("/sante")
    assert r.status_code == 200 and r.json()["statut"] == "ok"


def test_prediction_format():
    r = client.post("/predire", json=ABONNE)
    assert r.status_code == 200
    corps = r.json()
    assert 0.0 <= corps["probabilite_churn"] <= 1.0
    assert corps["risque"] in {"eleve", "faible"}


def test_abonne_a_risque():
    assert client.post("/predire", json=ABONNE).json()["risque"] == "eleve"


def test_valeur_negative_rejetee():
    assert client.post("/predire", json={**ABONNE, "jours_inactifs": -1}).status_code == 422


def test_metriques_exposees():
    client.post("/predire", json=ABONNE)
    r = client.get("/metrics")
    assert "churn_requetes_total" in r.text
