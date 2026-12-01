"""Génère un jeu de données synthétique de churn (abonnés mobiles)."""
import numpy as np
import pandas as pd

VARIABLES = ["anciennete_mois", "recharge_mensuelle_fcfa", "appels_service_client",
             "jours_inactifs", "data_go_mois", "nb_offres_souscrites"]


def generer(n: int = 5000, graine: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(graine)
    df = pd.DataFrame({
        "anciennete_mois": rng.integers(1, 120, n),
        "recharge_mensuelle_fcfa": rng.gamma(2.0, 4000, n).round(-2),
        "appels_service_client": rng.poisson(1.2, n),
        "jours_inactifs": rng.integers(0, 30, n),
        "data_go_mois": rng.gamma(1.5, 3.0, n).round(1),
        "nb_offres_souscrites": rng.integers(1, 6, n),
    })
    score = (-1.2 - 0.02 * df.anciennete_mois + 0.45 * df.appels_service_client
             + 0.09 * df.jours_inactifs - 0.00004 * df.recharge_mensuelle_fcfa
             - 0.25 * df.nb_offres_souscrites)
    df["churn"] = (rng.random(n) < 1 / (1 + np.exp(-score))).astype(int)
    return df


if __name__ == "__main__":
    import os
    os.makedirs("data", exist_ok=True)
    generer().to_csv("data/abonnes.csv", index=False)
    print("data/abonnes.csv écrit")
