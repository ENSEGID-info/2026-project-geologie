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


geologie_decoupee_ossau = separer_bassin_ossau("H:\TD_info\donnees\Donnees_Projets_Info_1A\CartesGeol\CartesGeol\France\GEO050K_HARM_064\GEO050K_HARM_064_S_FGEOL_2154.shp",
                 "H:\TD_info\donnees\Donnees_Projets_Info_1A\\bassins_versants.shp",
                "H:\TD_info\donnees\geologie_decoupee_ossau.shp")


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

geologie_decoupee_haute_soule = separer_bassin_haute_soule("H:\TD_info\donnees\Donnees_Projets_Info_1A\CartesGeol\CartesGeol\France\GEO050K_HARM_064\GEO050K_HARM_064_S_FGEOL_2154.shp",
                        "H:\TD_info\donnees\Donnees_Projets_Info_1A\\bassins_versants.shp",
                   "H:\TD_info\donnees\geologie_decoupee_haute_soule.shp")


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

    geologie_avec_lithologie_ossau = geologie_decoupee_ossau.merge(table[["NOTATION", "classe", "classe_nom", "erodabilite"]],on="NOTATION",how="left")
    
    geologie_avec_lithologie_ossau.to_file(chemin_sauvegarde_fichier, driver="ESRI Shapefile")
    
    return geologie_avec_lithologie_ossau 

pass

geologie_avec_lithologie_ossau  = associer_info_ossau(geologie_decoupee_ossau,
                     "H:\TD_info\donnees\Donnees_Projets_Info_1A\CartesGeol\CartesGeol\France\GEO050K_HARM_064\correspondance_lithologie_064.csv",
                     "H:\TD_info\donnees\geologie_avec_lithologie_ossau")
                      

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

    geologie_avec_lithologie_haute_soule=geologie_decoupee_haute_soule.merge(table[["NOTATION", "classe", "classe_nom","erodabilite"]],on="NOTATION",how="left")

    geologie_avec_lithologie_haute_soule.to_file(chemin_sauvegarde_fichier, driver="ESRI Shapefile")    
    
    return geologie_avec_lithologie_haute_soule  

pass

geologie_avec_lithologie_haute_soule = associer_info_haute_soule(geologie_decoupee_haute_soule,
                        "H:\TD_info\donnees\Donnees_Projets_Info_1A\CartesGeol\CartesGeol\France\GEO050K_HARM_064\correspondance_lithologie_064.csv",
                        "H:\TD_info\donnees\geologie_avec_lithologie_haute_soule")


