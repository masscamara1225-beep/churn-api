"""Entraîne le modèle de churn et écrit modele/modele.joblib + modele/metriques.json."""
import json
import os
import subprocess
from datetime import datetime, timezone

import joblib
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import f1_score, roc_auc_score
from sklearn.model_selection import train_test_split

from src.donnees import VARIABLES, generer

GRAINE = 42


def version_git() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True,
                                       stderr=subprocess.DEVNULL).strip()
    except Exception:
        return os.getenv("GITHUB_SHA", "inconnu")[:7]


def main() -> None:
    df = pd.read_csv("data/abonnes.csv") if os.path.exists("data/abonnes.csv") else generer()
    X_tr, X_te, y_tr, y_te = train_test_split(df[VARIABLES], df.churn, test_size=0.25,
                                              stratify=df.churn, random_state=GRAINE)
    modele = HistGradientBoostingClassifier(max_depth=4, learning_rate=0.001, max_iter=20,
                                            random_state=GRAINE).fit(X_tr, y_tr)
    proba = modele.predict_proba(X_te)[:, 1]
    metriques = {
        "auc": round(float(roc_auc_score(y_te, proba)), 4),
        "f1": round(float(f1_score(y_te, proba >= 0.5)), 4),
        "taux_churn": round(float(df.churn.mean()), 4),
        "commit": version_git(),
        "date": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    os.makedirs("modele", exist_ok=True)
    joblib.dump(modele, "modele/modele.joblib")
    with open("modele/metriques.json", "w", encoding="utf-8") as f:
        json.dump(metriques, f, indent=2)
    print(json.dumps(metriques, indent=2))


if __name__ == "__main__":
    main()
