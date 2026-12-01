"""Porte de qualité : échoue (code 1) si le modèle ne respecte pas les seuils."""
import json
import sys

with open("seuils.json", encoding="utf-8") as f:
    seuils = json.load(f)
with open("modele/metriques.json", encoding="utf-8") as f:
    m = json.load(f)

echecs = [f"{k} = {m[k]} < {v}" for k, v in seuils.items() if m[k] < v]
if echecs:
    print("PORTE DE QUALITÉ : ÉCHEC ->", "; ".join(echecs))
    sys.exit(1)
print("PORTE DE QUALITÉ : OK", {k: m[k] for k in seuils})
