#Luma 

import geopandas as gpd

import numpy as np 

import pandas as pd

import matplotlib.pyplot as plt

import rasterio as rst

from rasterio.features import rasterize

def separer_bassin_ossau (chemin_carte_geologique: str,  
                          chemin_limite_bassin: str,
                          chemin_sauvegarde_fichier : str, ) -> gpd.GeoDataFrame :
    """Extraire de la carte géologique l étendue du bassin avec la fonction geopandas.clip (à faire deux fois)

    Paramètres
    ---------
    chemin_carte_geologique : str
    d’accès à la carte géologique (shapefile)
    chemin_limite_bassin : str
    d’accès aux contours du bassin (shapefile)

    return
    ---------
    geologie_decoupee : gpd.GeoDataFrame
    couche géologique découpée en Lambert 93	
    """
   
    map=gpd.read_file(chemin_carte_geologique)

    map93=map.to_crs(epsg=2154)

    bassin=gpd.read_file(chemin_limite_bassin)
    
    bassin = bassin[bassin["vallee"] == "Ossau"]

    bassin93=bassin.to_crs(epsg=2154)
       
    geologie_decoupee_ossau=gpd.clip(map93,bassin93)
        
    geologie_decoupee_ossau.to_file(chemin_sauvegarde_fichier, driver="ESRI Shapefile")

    return geologie_decoupee_ossau


#a = separer_bassin_ossau("H:\TD_info\donnees\Donnees_Projets_Info_1A\CartesGeol\CartesGeol\France\GEO050K_HARM_064\GEO050K_HARM_064_S_FGEOL_2154.shp",
 #                        "H:\TD_info\donnees\Donnees_Projets_Info_1A\\bassins_versants.shp",
  #                       "H:\TD_info\donnees\geologie_decoupee_ossau.shp")


def separer_bassin_haute_soule (chemin_carte_geologique: str,
                                chemin_limite_bassin: str,
                                chemin_sauvegarde_fichier : str, ) -> gpd.GeoDataFrame :
    """Extraire de la carte géologique l étendue du bassin avec la fonction geopandas.clip

    Paramètres
    ---------
    chemin_carte_geologique : str
    d’accès à la carte géologique (shapefile)
    chemin_limite_bassin : str
    d’accès aux contours du bassin (shapefile)

    return
    ---------
    geologie_decoupee : gpd.GeoDataFrame
    couche géologique découpée en Lambert 93	
    """
   
    map=gpd.read_file(chemin_carte_geologique)

    map93=map.to_crs(epsg=2154)

    bassin=gpd.read_file(chemin_limite_bassin)
    
    bassin = bassin[bassin["vallee"] == "Haute-Soule"]

    bassin93=bassin.to_crs(epsg=2154)
       
    geologie_decoupee_haute_soule=gpd.clip(map93,bassin93)
        
    geologie_decoupee_haute_soule.to_file(chemin_sauvegarde_fichier, driver="ESRI Shapefile")

    return geologie_decoupee_haute_soule 

#b = separer_bassin_haute_soule("H:\TD_info\donnees\Donnees_Projets_Info_1A\CartesGeol\CartesGeol\France\GEO050K_HARM_064\GEO050K_HARM_064_S_FGEOL_2154.shp",
        #                 "H:\TD_info\donnees\Donnees_Projets_Info_1A\\bassins_versants.shp",
        #                 "H:\TD_info\donnees\geologie_decoupee_haute_soule.shp"
         #                )


def associer_info_ossau ( geologie_decoupee_ossau : gpd.GeoDataFrame , 
                         chemin_table_correspondace : str,
                         chemin_sauvegarde_fichier : str ) -> gpd.GeoDataFrame : 
    """ Associe à la carte la table d’infos : la classe des roches et  l’érodabilité avec la fonction merge
	
	Paramètres
    ---------
	geologie_decoupee : gpd.GeoDataFrame
        couche géologique découpée en Lambert 93
            chemin_table_correspondance : str
	chemin d’accès de la table des correspondances de la lithologie 

    return
    ---------
    geologie_avec_lithologie_ossau : gpd.GeoDataFrame
    """

    table=pd.read_csv(chemin_table_correspondace)

    geologie_avec_lithologie_ossau = geologie_decoupee_ossau.merge(table[["NOTATION", "classe", "classe_nom"]],on="NOTATION",how="left")
    
    geologie_avec_lithologie_ossau.to_file(chemin_sauvegarde_fichier, driver="ESRI Shapefile")
    
    return geologie_avec_lithologie_ossau 

pass

#c = associer_info_ossau(a,
  #                      "H:\TD_info\donnees\Donnees_Projets_Info_1A\CartesGeol\CartesGeol\France\GEO050K_HARM_064\correspondance_lithologie_064.csv",
   #                     "H:\TD_info\donnees\geologie_avec_lithologie_ossau")
                      

def associer_info_haute_soule ( geologie_decoupee_haute_soule : gpd.GeoDataFrame , 
                               chemin_table_correspondace : str,
                               chemin_sauvegarde_fichier : str ) -> gpd.GeoDataFrame : 
    """ Associe à la carte la table d’infos : la classe des roches et  l’érodabilité avec la fonction merge
	
	Paramètres
    ---------
	geologie_decoupee : gpd.GeoDataFrame
        couche géologique découpée en Lambert 93
            chemin_table_correspondance : str
	chemin d’accès de la table des correspondances de la lithologie 

    return
    ---------
    geologie_avec_lithologie_haute_soule : gpd.GeoDataFrame
    """

    table=pd.read_csv(chemin_table_correspondace)

    geologie_avec_lithologie_haute_soule=geologie_decoupee_haute_soule.merge(table[["NOTATION", "classe", "classe_nom"]],on="NOTATION",how="left")

    geologie_avec_lithologie_haute_soule.to_file(chemin_sauvegarde_fichier, driver="ESRI Shapefile")    
    
    return geologie_avec_lithologie_haute_soule  

pass

#d = associer_info_haute_soule(b,
    #                    "H:\TD_info\donnees\Donnees_Projets_Info_1A\CartesGeol\CartesGeol\France\GEO050K_HARM_064\correspondance_lithologie_064.csv",
       #                 "H:\TD_info\donnees\geologie_avec_lithologie_haute_soule")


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

    colonne = "classe"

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

    colonne = "classe"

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

plt.colorbar(label="Classe géologique")

plt.title("Carte géologique du secteur Haute-Soule")
plt.xlabel("Colonnes")
plt.ylabel("Lignes")

plt.xlim(3400, 4750)
plt.ylim(2000, 750)

plt.show()
plt.show()

