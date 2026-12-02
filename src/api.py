"""Service d'inférence du modèle de churn, instrumenté pour Prometheus."""
import json
import os
import time

import joblib
import pandas as pd
from fastapi import FastAPI, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from pydantic import BaseModel, Field

from src.donnees import VARIABLES

DOSSIER = os.getenv("DOSSIER_MODELE", "modele")
modele = joblib.load(f"{DOSSIER}/modele.joblib")
with open(f"{DOSSIER}/metriques.json", encoding="utf-8") as f:
    INFOS = json.load(f)
VERSION = os.getenv("VERSION_APP", "dev")

app = FastAPI(title="Prédiction du churn", version=VERSION)
REQUETES = Counter("churn_requetes_total", "Requêtes de prédiction", ["resultat"])
LATENCE = Histogram("churn_latence_secondes", "Latence de prédiction",
                    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1))


class Abonne(BaseModel):
    anciennete_mois: int = Field(..., ge=0, le=600)
    recharge_mensuelle_fcfa: float = Field(..., ge=0)
    appels_service_client: int = Field(..., ge=0)
    jours_inactifs: int = Field(..., ge=0, le=31)
    data_go_mois: float = Field(..., ge=0)
    nb_offres_souscrites: int = Field(..., ge=0)


@app.get("/sante")
def sante() -> dict:
    return {
        "statut": "ok",
        "service": "churn-api",
        "version_app": VERSION,
        "commit_modele": INFOS.get("commit"),
    }

@app.post("/predire")
def predire(a: Abonne) -> dict:
    t0 = time.perf_counter()  # noqa: F841  (utilisé après le TODO C1)
    x = pd.DataFrame([a.model_dump()])[VARIABLES]
    proba = float(modele.predict_proba(x)[0, 1])
    risque = "eleve" if proba >= 0.5 else "faible"
    REQUETES.labels(resultat=risque).inc()
    LATENCE.observe(time.perf_counter() - t0)
    return {"probabilite_churn": round(proba, 4), "risque": risque, "version_app": VERSION}


@app.get("/metrics")
def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
