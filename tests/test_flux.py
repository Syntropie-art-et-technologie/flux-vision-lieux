"""Tests DS10 : agrégats uniquement, occupation cohérente, scénarios ordonnés."""
import csv
import os
import sys
import unittest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))

from flux import agregation, scenarios  # noqa: E402


class TestFlux(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.chemin = os.path.join(RACINE, "data", "comptages.csv")
        cls.lignes = agregation.charger(cls.chemin)

    def test_schema_agregats_uniquement(self):
        with open(self.chemin, newline="", encoding="utf-8") as flux:
            colonnes = next(csv.reader(flux))
        # Aucune colonne d'identité, de trajectoire ou d'image :
        # le capteur compte des passages, le système connaît des nombres.
        self.assertEqual(colonnes, ["tranche", "heure", "capteur", "passages"])

    def test_occupation_coherente(self):
        occupations, alertes = agregation.occupation(self.lignes)
        self.assertEqual(alertes, 0)
        for salle in agregation.SALLES:
            self.assertTrue(all(l["occupation"] >= 0 for l in occupations[salle]))
            # À la fermeture, chaque salle est vide.
            self.assertEqual(occupations[salle][-1]["occupation"], 0)

    def test_conservation_batiment(self):
        totaux = agregation.totaux_par_capteur(self.lignes)
        self.assertEqual(totaux["entree_batiment"], totaux["sortie_batiment"])
        self.assertGreater(totaux["entree_batiment"], 200)

    def test_scenarios_ordonnes(self):
        # Le vernissage est un événement de soirée : son effet se lit sur
        # le pic de soirée (tranches à partir de 18h00), non sur le pic du jour.
        def pic_soiree(occupations):
            return max(l["occupation"] for s in agregation.SALLES
                       for l in occupations[s] if l["tranche"] >= 32)
        occupations_base, _ = agregation.occupation(self.lignes)
        occ_v, _ = agregation.occupation(scenarios.appliquer(self.lignes, "vernissage"))
        self.assertGreater(pic_soiree(occ_v), pic_soiree(occupations_base))
        # Pluie : la matinée (tranches 0 à 11) passe sous le niveau ordinaire.
        matin_base = sum(l["passages"] for l in self.lignes
                         if l["capteur"] == "entree_batiment" and l["tranche"] < 12)
        matin_pluie = sum(l["passages"] for l in scenarios.appliquer(self.lignes, "pluie")
                          if l["capteur"] == "entree_batiment" and l["tranche"] < 12)
        self.assertLess(matin_pluie, matin_base)


if __name__ == "__main__":
    unittest.main()
