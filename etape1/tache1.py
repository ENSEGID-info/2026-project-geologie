#Luma 

import geopandas as gpd

import numpy as np 

import pandas as pd

import matplotlib.pyplot as plt

import rasterio as rst

def separer_les_deux_bassins (chemin_carte_geologique: str, 
                              chemin_limite_bassin: str) -> gpd.GeoDataFrame :
    """Extraire de la carte géologique l étendue du bassin avec la fonction geopandas.clip (à faire deux fois)

    Paramètres
    ---------
    chemin_carte_geologique : str
  		chemin d’accès à la carte géologique (shapefile)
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

    bassin93=bassin.to_crs(epsg=2154)
   
    geologie_decoupee=gpd.clip(map93,bassin93)
    
    gpd.to_file(geologie_decoupee, driver="ESRI Shapefile")

    return geologie_decoupee
    


def associer_info ( geologie_decoupee : gpd.GeoDataFrame , chemin_table_correspondace : str) -> gpd.GeoDataFrame : 
    """ Associe à la carte la table d’infos : la classe des roches et  l’érodabilité avec la fonction merge
	
	Paramètres
    ---------
	geologie_decoupee : gpd.GeoDataFrame
        couche géologique découpée en Lambert 93
            chemin_table_correspondance : str
	chemin d’accès de la table des correspondances de la lithologie 

    return
    ---------
    geologie_avec_lithologie : gpd.GeoDataFrame
    """

    table=pd.read_csv(chemin_table_correspondace)

    geologie_avec_lithologie=geologie_decoupee.merge(table,on="truc unique qui identifie les info qu'on veut lier",how="mode de jointure des tables")

    return geologie_avec_lithologie

pass

t = separer_les_deux_bassins("H:\TD_info\donnees\Donnees_Projets_Info_1A\CartesGeol\CartesGeol\France\GEO050K_HARM_064\GEO050K_HARM_064_S_FGEOL_2154.shp",
                         "H:\TD_info\donnees\Donnees_Projets_Info_1A\\bassins_versants.shp")
