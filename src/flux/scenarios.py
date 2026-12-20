"""Scénarios de fréquentation : transformer les mêmes comptages en décisions.

Un scénario transforme les comptages de base selon des hypothèses
documentées ; l'occupation se recalcule ensuite à l'identique. La
comparaison des pics et des profils par salle nourrit les décisions de
programmation, d'ouverture de salles et de renfort d'accueil — le niveau
« représentation et scénarios » de la méthode DS10.

- ordinaire : les comptages tels quels ;
- vernissage : une vague d'arrivées du soir s'ajoute à la journée — le
  scénario injecte des passages d'entrée entre 18h00 et 19h30 (profil
  déclaré ci-dessous), répartis entre les salles, avec leurs sorties ;
  son effet se lit sur le pic de soirée ;
- pluie : matinée creuse (×0,7 avant 13h00), report sur l'après-midi (×1,15).
"""

# Vague du soir du scénario vernissage : arrivées par tranche de 15 min
# à partir de 18h00 (tranches 32 à 37).
VAGUE_VERNISSAGE = [16, 20, 14, 8, 4, 0]


def _facteur(nom, tranche):
    heure = 10 + tranche // 4
    if nom == "pluie":
        return 0.7 if heure < 13 else 1.15
    return 1.0


def _ajouter(comptes, capteur, tranche, valeur):
    tranche = min(tranche, 37)
    comptes[(capteur, tranche)] = comptes.get((capteur, tranche), 0) + valeur


def appliquer(lignes, nom):
    """Renvoie une copie des comptages transformée par le scénario nommé."""
    comptes = {}
    heures = {}
    for l in lignes:
        facteur = _facteur(nom, l["tranche"])
        comptes[(l["capteur"], l["tranche"])] = int(round(l["passages"] * facteur))
        heures[l["tranche"]] = l["heure"]
    if nom == "vernissage":
        for i, arrivees in enumerate(VAGUE_VERNISSAGE):
            t = 32 + i
            if arrivees == 0:
                continue
            _ajouter(comptes, "entree_batiment", t, arrivees)
            # Chaque visiteur du soir entre en Salle A ; une partie poursuit.
            _ajouter(comptes, "entree_salle_a", t, arrivees)
            _ajouter(comptes, "sortie_salle_a", t + 3, arrivees)
            vers_b = int(round(arrivees * 0.6))
            _ajouter(comptes, "entree_salle_b", t + 1, vers_b)
            _ajouter(comptes, "sortie_salle_b", t + 4, vers_b)
            vers_atelier = int(round(arrivees * 0.4))
            _ajouter(comptes, "entree_atelier", t + 2, vers_atelier)
            _ajouter(comptes, "sortie_atelier", t + 4, vers_atelier)
            _ajouter(comptes, "sortie_batiment", t + 5, arrivees)
    sortie = []
    for (capteur, tranche), passages in sorted(comptes.items()):
        sortie.append({
            "tranche": tranche, "heure": heures.get(tranche, ""),
            "capteur": capteur, "passages": passages,
        })
    return sortie


SCENARIOS = ["ordinaire", "vernissage", "pluie"]
