#Lucile D
import geopandas as gpd
import pandas as pd

def associer_lithologie_profils(
    profils: pd.DataFrame, couche_litho: gpd.GeoDataFrame
  ) -> gpd.GeoDataFrame:
    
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
    points = gpd.GeoDataFrame(
        profils.copy(),
        geometry=gpd.points_from_xy(profils["x_m"], profils["y_m"]),
        crs="EPSG:2154",
        )
    if couche_litho.crs != points.crs:
        couche_litho = couche_litho.to_crs(points.crs)
            
        litho = couche_litho[["classe_roche", "indice_erodabilite", "geometry"]]
    
        resultat = gpd.sjoin(points, litho, how="left", predicate="within")
        resultat = resultat[~resultat.index.duplicated(keep="first")]
        return resultat.drop(columns="index_right")




