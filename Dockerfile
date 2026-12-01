# TODO (A1) : Dockerfile multi-étapes
# ---------- Étape 1 « builder » ----------
#  - partir de python:3.12-slim
#  - créer un environnement virtuel /opt/venv et y installer requirements.txt
#
# ---------- Étape 2 « exécution » ----------
#  - repartir de python:3.12-slim
#  - créer un utilisateur non privilégié
#  - copier /opt/venv depuis l'étape builder, l'ajouter au PATH
#  - copier src/ et modele/ dans /app
#  - recevoir l'argument de construction VERSION_APP et l'exposer en variable d'environnement
#  - exposer le port 8000, ajouter un HEALTHCHECK sur /sante
#  - lancer : uvicorn src.api:app --host 0.0.0.0 --port 8000
