from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.mask import mask
from rasterio.merge import merge
from shapely.ops import unary_union

def masquer_mnt(
    chemin_mnt: str,
    geometries: gpd.GeoSeries,
    chemin_sortie: str,
    invert: bool = False,
) -> str:
   
    if geometries.empty:
        raise ValueError("geometries est vide")

    with rasterio.open(chemin_mnt) as source:
        if geometries.crs is not None and geometries.crs != source.crs:
            geometries = geometries.to_crs(source.crs)
        nodata = source.nodata if source.nodata is not None else NODATA_DEFAUT
        donnees, transformation = mask(
            source,
            list(geometries),
            invert=invert,
            crop=not invert, 
            nodata=nodata,
        )
        profil = source.profile.copy()

    profil.update(
        height=donnees.shape[1],
        width=donnees.shape[2],
        transform=transformation,
        nodata=nodata,
    )
    with rasterio.open(chemin_sortie, "w", **profil) as sortie:
        sortie.write(donnees)
    return str(chemin_sortie)