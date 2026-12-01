import json


def test_metriques_presentes():
    with open("modele/metriques.json", encoding="utf-8") as f:
        m = json.load(f)
    assert {"auc", "f1", "commit"} <= m.keys()


def test_modele_meilleur_que_le_hasard():
    with open("modele/metriques.json", encoding="utf-8") as f:
        assert json.load(f)["auc"] > 0.5
