import geopandas as gpd

import numpy as np 

import pandas as pd

import matplotlib.pyplot as plt

import rasterio as rst

from rasterio.features import rasterize


def raster_erodabilite_ossau (geologie_avec_lithologie_ossau: gpd.GeoDataFrame,chemin_mnt: str) -> np.ndarray:
    """
    Transforme la carte géologique avec la lithologie en raster
    en utilisant rasterio.features.rasterize.

    Paramètres
    ----------
    geologie_avec_lithologie_ossau : gpd.GeoDataFrame
        Couche géologique découpée et enrichie avec les classes de roches.
    chemin_mnt : str
        Chemin du fichier MNT de résolution 5 mètres.

    Retour
    ------
    carte_geologie_mnt_ossau : np.ndarray
        Tableau raster d'érodabilité aligné sur le MNT.
        
    """
    geologie_avec_lithologie_ossau = gpd.read_file(
        r"H:\TD_info\donnees\geologie_avec_lithologie_ossau\geologie_avec_lithologie_ossau.shp")
    
    with rst.open(chemin_mnt) as src:
        transform = src.transform
        hauteur = src.height
        largeur = src.width
        crs_mnt = src.crs
        profil = src.profile.copy()

    if geologie_avec_lithologie_ossau.crs != crs_mnt:
        geologie_avec_lithologie_ossau = geologie_avec_lithologie_ossau.to_crs(crs_mnt)

    colonne = "erodabilit"

    if colonne not in geologie_avec_lithologie_ossau.columns:
        raise ValueError(
            f"La colonne '{colonne}' est absente du GeoDataFrame."
        )
    geomettries_valeurs = ((geom, valeur)
        for geom, valeur in zip(
            geologie_avec_lithologie_ossau.geometry,
            geologie_avec_lithologie_ossau[colonne]
        )
        if geom is not None and not geom.is_empty and valeur is not None
    )
    carte_geologie_mnt_ossau = rasterize(
        shapes=geomettries_valeurs,
        out_shape=(hauteur, largeur),
        transform=transform,
        fill=0,
        dtype=np.float32,
        all_touched=False
    )
    
    with rst.open(chemin_mnt) as src:
        profil = src.profile.copy()

    profil.update(
        driver="GTiff",
        count=1,
        dtype="float32"
            )

    return carte_geologie_mnt_ossau



geologie_avec_lithologie_ossau = gpd.read_file(
    r"H:\TD_info\donnees\geologie_avec_lithologie_ossau\geologie_avec_lithologie_ossau.shp"
)

chemin_mnt = r"H:\TD_info\donnees\Donnees_Projets_Info_1A\DEM\DEM\rasters_SRTMGL1\output_SRTMGL1.tif"

e = raster_erodabilite_ossau(
    geologie_avec_lithologie_ossau,
    chemin_mnt
)

chemin_sortie = r"H:\TD_info\donnees\erodabilite_ossau.tif"

with rst.open(chemin_mnt) as src:
    profil = src.profile.copy()

profil.update(
    driver="GTiff",
    count=1,
    dtype="float32"
)

with rst.open(
    r"H:\TD_info\donnees\erodabilite_ossau.tif",
    "w",
    **profil
) as dst:
    dst.write(e.astype(np.float32), 1)
    

with rst.open(chemin_mnt) as src:
    profil = src.profile.copy()

profil.update(
    driver="GTiff",
    count=1,
    dtype="float32"
)

with rst.open(
    r"H:\TD_info\donnees\erodabilite_ossau.tif",
    "w",
    **profil
) as dst:
    dst.write(e.astype(np.float32), 1)   
    
plt.figure(figsize=(10, 8))

plt.imshow(e, cmap="viridis")

plt.colorbar(label="Érodabilité")

plt.title("Carte d'érodabilité du secteur d'Ossau")
plt.xlabel("Colonnes")
plt.ylabel("Lignes")
plt.xlim(5000, 6250)
plt.ylim(2500, 750)

plt.show()

    
def raster_erodabilite_haute_soule(geologie_avec_lithologie_haute_soule: gpd.GeoDataFrame,chemin_mnt: str) -> np.ndarray:
    """
    Transforme la carte géologique avec la lithologie en raster
    en utilisant rasterio.features.rasterize.

    Paramètres
    ----------
    geologie_avec_lithologie_haute_soule : gpd.GeoDataFrame
        Couche géologique découpée et enrichie avec les classes de roches.
    chemin_mnt : str
        Chemin du fichier MNT de résolution 5 mètres.

    Retour
    ------
    carte_geologie_mnt_haute_soule: np.ndarray
        Tableau raster d'érodabilité aligné sur le MNT.
        
    """
    geologie_avec_lithologie_haute_soule = gpd.read_file(
        r"H:\TD_info\donnees\geologie_avec_lithologie_haute_soule\geologie_avec_lithologie_haute_soule.shp")
    
    with rst.open(chemin_mnt) as src:
        transform = src.transform
        hauteur = src.height
        largeur = src.width
        crs_mnt = src.crs
        profil = src.profile.copy()

    if geologie_avec_lithologie_haute_soule.crs != crs_mnt:
        geologie_avec_lithologie_haute_soule = geologie_avec_lithologie_haute_soule.to_crs(crs_mnt)

    colonne = "erodabilit"

    if colonne not in geologie_avec_lithologie_haute_soule.columns:
        raise ValueError(
            f"La colonne '{colonne}' est absente du GeoDataFrame."
        )
    geomettries_valeurs = ((geom, valeur)
        for geom, valeur in zip(
            geologie_avec_lithologie_haute_soule.geometry,
            geologie_avec_lithologie_haute_soule[colonne]
        )
        if geom is not None and not geom.is_empty and valeur is not None
    )
    carte_geologie_mnt_haute_soule = rasterize(
        shapes=geomettries_valeurs,
        out_shape=(hauteur, largeur),
        transform=transform,
        fill=0,
        dtype=np.float32,
        all_touched=False
    )
    
    with rst.open(chemin_mnt) as src:
        profil = src.profile.copy()

    profil.update(
        driver="GTiff",
        count=1,
        dtype="float32"
            )

    return carte_geologie_mnt_haute_soule

geologie_avec_lithologie_haute_soule = gpd.read_file(
    r"H:\TD_info\donnees\geologie_avec_lithologie_haute_soule\geologie_avec_lithologie_haute_soule.shp"
)

chemin_mnt = r"H:\TD_info\donnees\Donnees_Projets_Info_1A\DEM\DEM\rasters_SRTMGL1\output_SRTMGL1.tif"

f = raster_erodabilite_haute_soule(
    geologie_avec_lithologie_haute_soule,
    chemin_mnt
)

chemin_sortie = r"H:\TD_info\donnees\erodabilite_haute_soule.tif"

with rst.open(chemin_mnt) as src:
    profil = src.profile.copy()

profil.update(
    driver="GTiff",
    count=1,
    dtype="float32"
)

with rst.open(chemin_sortie, "w", **profil) as dst:
    dst.write(f.astype(np.float32), 1)

plt.figure(figsize=(10, 8))

plt.imshow(f, cmap="viridis")

plt.colorbar(label="Érodabilité")

plt.title("Carte d'érodabilité du secteur Haute-Soule")
plt.xlabel("Colonnes")
plt.ylabel("Lignes")

plt.xlim(3400, 4750)
plt.ylim(2000, 750)

plt.show()
plt.show()



carte_erodabilite = np.where(e != 0, e, f)

plt.figure(figsize=(12, 10))

plt.imshow(carte_erodabilite, cmap="viridis")

plt.colorbar(label="Érodabilité")

plt.title("Carte d'érodabilité des secteurs Ossau et Haute-Soule")
plt.xlabel("Colonnes")
plt.ylabel("Lignes")

plt.xlim(3250, 6250)
plt.ylim(2500, 750)

plt.show()

