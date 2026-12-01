# TP DevOps – Industrialiser un modèle de churn

    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements-dev.txt
    python src/donnees.py && python -m src.entrainer && python src/porte_qualite.py
    ruff check . && pytest -q
    docker compose up -d --build        # API :8000, Prometheus :9090
    python src/generer_trafic.py http://localhost:8000/predire 120
