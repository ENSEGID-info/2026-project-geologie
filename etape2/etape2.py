"""Étape 2 : traitement ou analyse des données.

Ce fichier enchaîne les tâches du sous-groupe 2.
Renommez tache1.py, tache2.py, tache3.py selon ce qu'ils font,
et mettez à jour les imports ci-dessous.
"""


from tache1 import masquer_mnt, tirer_points_hasard, extraire_contacts, comparer_distances
from tache2 import assembler_mnt, associer_lithologie_profils
from tache3 import calculer_moyenne
from pathlib import Path

import geopandas as gpd


def etape2_main(donnees):
    """Exécute l'étape 2. 'donnees' = dossier de travail (H:\\TD_info\\donnees)."""
    print("Exécution de l'étape 2...")

    dossier_dalles = r"C:\Users\ldesagher\Downloads\DEM\DEM\RGEALTI_2-0_5M_ASC_LAMB93-IGN69_D064_2021-04-19\RGEALTI\1_DONNEES_LIVRAISON_2021-10-00009\RGEALTI_MNT_5M_ASC_LAMB93_IGN69_D064"

    dossier = Path(donnees)
    fichier_mnt = dossier / "MNT_D064.tif"
    fichier_masque = dossier / "MNT_D064_masque.tif"

    # 1. Assemblage -> crée MNT_D064.tif
    assembler_mnt(dossier_dalles, fichier_mnt)

    # 2. Masquage -> crée MNT_D064_masque.tif
    zone = gpd.read_file(dossier / "ma_zone.shp").geometry
    masquer_mnt(fichier_mnt, zone, fichier_masque)

    return 


etape2_main(r"H:\TD_info\donnees\MNT_D064",r"H:\TD_info\donnees")