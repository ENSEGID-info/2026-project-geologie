#Adrien
import pandas as pd
import geopandas as gpd
import shapely.lines as shpl

def decoupage_fa_bave(chemin_carte_failles: str, chemin_limite_bassin: str):
    
    map=gpd.read_file(chemin_carte_failles)
    
    carfaille=map.to_crs(epsg=2154)
    
    bassin=gpd.read_file(chemin_limite_bassin)
    
    bassin93=bassin.to_crs(epsg=2154)
    
    failles_decoupees=gpd.clip(carfaille, bassin93)
    
    return (failles_decoupees)
    

def tableau_failles ("(H:)\TD_info\donnes\Failles\Donnees_Projets_Info_1A\CartesGeol\CartesGeol\France\GEO050K_HARM_064\GEO050K_HARM_064_L_STRUCT.shp", bassin : gpd GeoDataFrame):
    
    """Créer un tableau regroupant les failles et leurs caractéristiques.
        Parameters
        ----------
        GEO050K_HARM_064_L_STRUCT : float list
            Information sur les failles avec l'ensemble de leurs caractéristiques.
            shapely.line -->création du tableau avec informations sur les failles.
        Returns
        -------
        info_failles : csv or gpd.GeoDataFrame
            longueur des failles en km, densité des failles en km/km2
        A APPLIQUER POUR LES DEUX BASSINS
        Rendu sous la forme d'un tableau en 1x2 avec seulement deux valeurs
    """
    
    pass
