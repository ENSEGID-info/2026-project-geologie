#Luma 

def séparer_les_deux_bassins (chemin_carte_geologique: str, chemin_limite_bassin: str) -> gpd.GeoDataFrame :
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
pass

## 2- Ajouter les classes de roches et les indices d'érodabilité.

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
pass
