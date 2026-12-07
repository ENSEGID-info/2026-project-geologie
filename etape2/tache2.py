#Lucile D
import geopandas as gpd
import pandas as pd

def associer_lithologie_profils(
    profils: pd.DataFrame, couche_litho: gpd.GeoDataFrame
)-> gpd.GeoDataFrame :
    """
    SUMMARY.

    Parameters
    ----------
    profil : pd.DataFrame
        Profils en long, colone id_cours_eau, x_m, y_m (Lambert 93)
    couche_litho : gpd.GeoDataFrame
        Polygoness lithologiques (Lambert 93), colonnes classe_roche et indice_érodabilité (sans unité)

    Returns
    -------
    gpd.GeoDataFrame
        Points des profils (Lambert 93) avec les colonnes supplémentaires classe_roche et indice_erodabilité.
    """

    pass
    
