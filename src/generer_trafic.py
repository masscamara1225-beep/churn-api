"""Envoie des requêtes aléatoires à l'API pendant N secondes (sans dépendance externe)."""
import json
import random
import sys
import time
import urllib.request

URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000/predire"
DUREE = int(sys.argv[2]) if len(sys.argv) > 2 else 60

fin, n = time.time() + DUREE, 0
while time.time() < fin:
    abonne = {
        "anciennete_mois": random.randint(1, 120),
        "recharge_mensuelle_fcfa": random.randint(500, 30000),
        "appels_service_client": random.randint(0, 6),
        "jours_inactifs": random.randint(0, 30),
        "data_go_mois": round(random.uniform(0, 15), 1),
        "nb_offres_souscrites": random.randint(1, 5),
    }
    req = urllib.request.Request(
        URL, data=json.dumps(abonne).encode(), headers={"Content-Type": "application/json"}
    )
    urllib.request.urlopen(req).read()
    n += 1
    time.sleep(0.05)
print(f"{n} requêtes envoyées en {DUREE} s")
