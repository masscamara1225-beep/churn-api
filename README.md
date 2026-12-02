# churn-api – Industrialiser un modèle d'IA

TP DevOps / MLOps du cours « Technologies de l'IA » (Dr KAMAGATE), Master 2 IA, UFHB, 2026-2027.

**Binôme :** CAMARA Massaram et KRIZO Serge

Le dépôt contient une API FastAPI qui prédit le risque de résiliation (churn) d'un abonné mobile, et toute la chaîne de livraison autour : conteneur Docker, pipeline GitHub Actions, supervision Prometheus, versions et retour arrière.

- Image publiée : `ghcr.io/masscamara1225-beep/churn-api`
- Compte rendu : [docs/Compte_rendu_TP_DevOps_churn.pdf](docs/Compte_rendu_TP_DevOps_churn.pdf)

## La chaîne

| Étape | Outil | Bloque la livraison si… |
|---|---|---|
| Analyse statique | ruff | une règle est violée |
| Entraînement | scikit-learn | le script échoue |
| Porte de qualité | `src/porte_qualite.py` | AUC < 0,75 ou F1 < 0,35 |
| Tests | pytest (7 tests) | un test échoue |
| Image | Docker multi-étapes, utilisateur non root | la construction échoue |
| Test de fumée | curl sur `/sante` et `/predire` | le service ne répond pas |
| Publication | GHCR (étiquettes SHA, version, latest) | – |
| Supervision | Prometheus | – |

Le modèle validé par le job `qualite` est transmis au job `image` comme artefact : il est entraîné une seule fois.

## Lancer en local

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python src/donnees.py && python -m src.entrainer && python src/porte_qualite.py
ruff check . && pytest -q
```

Résultat attendu : AUC = 0,7771 et F1 = 0,3961, porte de qualité OK, 7 tests réussis.

## Lancer l'API et Prometheus

```bash
docker compose up -d --build
python src/generer_trafic.py http://localhost:8000/predire 180
```

- API : http://localhost:8000/sante
- Prometheus : http://localhost:9090 (Status > Target health, Alerts)

Alertes définies dans `monitoring/alertes.yml` : `ApiIndisponible` et `LatenceP95Elevee`.

## Versions

| Version | État |
|---|---|
| `v1.0.0` | Première version en production |
| `v1.1.0` | Bloquée par le pipeline (ruff), jamais publiée |
| `v1.1.1` | Ajout du champ `service` dans `/sante` |

La pull request `optim-rapide` reste volontairement ouverte : la porte de qualité la bloque (F1 = 0,0 < 0,35).

## Déployer une version et revenir en arrière

```bash
IMAGE=ghcr.io/masscamara1225-beep/churn-api:1.1.1 docker compose up -d --pull always api
curl localhost:8000/sante   # version_app = v1.1.1

IMAGE=ghcr.io/masscamara1225-beep/churn-api:1.0.0 docker compose up -d --pull always api
curl localhost:8000/sante   # version_app = v1.0.0
```

Les images sont construites en `amd64`. Sur un Mac Apple Silicon, ajouter `DOCKER_DEFAULT_PLATFORM=linux/amd64` devant la commande.
