"""Étape 1 : lecture ou préparation des données.

Ce fichier enchaîne les tâches du sous-groupe 1.
Renommez tache1.py, tache2.py, tache3.py selon ce qu'ils font,
et mettez à jour les imports ci-dessous.
"""

from .tache1 import separer_bassin_ossau, separer_bassin_haute_soule
from .tache2 import carte_lithologique, calculer_surfaces
from .tache3 import trier


def etape1_main():
    """Exécute l'étape 1 et renvoie les données préparées."""
    print("Exécution de l'étape 1...")
    geologie_decoupee_ossau = separer_bassin_ossau("H:\TD_info\donnees\Donnees_Projets_Info_1A\CartesGeol\CartesGeol\France\GEO050K_HARM_064\GEO050K_HARM_064_S_FGEOL_2154.shp",
                             "H:\TD_info\donnees\Donnees_Projets_Info_1A\\bassins_versants.shp",
                             "H:\TD_info\donnees\geologie_decoupee_ossau.shp")
    c = associer_info_ossau(geologie_decoupee_ossau,
                            "H:\TD_info\donnees\Donnees_Projets_Info_1A\CartesGeol\CartesGeol\France\GEO050K_HARM_064\correspondance_lithologie_064.csv",
                            "H:\TD_info\donnees\geologie_avec_lithologie_ossau")
    
    calculer_surfaces("H:/TD_info/donnees/geologie_avec_lithologie_haute_soule.zip")
