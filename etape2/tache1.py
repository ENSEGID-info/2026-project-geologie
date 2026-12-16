#Amaïa
from pathlib import Path
import geopandas as gpd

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

def tirer_points_hasard(
    cours_eau: gpd.GeoDataFrame, n: int, graine: int = 0
) -> gpd.GeoDataFrame:
    
    if n <= 0:
        raise ValueError("n doit etre un entier positif")
    lignes = cours_eau.explode(index_parts=False).reset_index(drop=True)
    lignes = lignes[lignes.geometry.length > 0].reset_index(drop=True)
    if lignes.empty:
        raise ValueError("cours_eau ne contient aucune ligne")

    longueurs = lignes.geometry.length.to_numpy()
    fins = np.cumsum(longueurs)
    debuts = fins - longueurs

    generateur = np.random.default_rng(graine)
    positions = generateur.uniform(0.0, fins[-1], size=n)  # m le long du reseau
    indices = np.searchsorted(fins, positions, side="right")
    indices = np.minimum(indices, len(lignes) - 1)

    points = [
        lignes.geometry.iloc[i].interpolate(pos - debuts[i])
        for pos, i in zip(positions, indices)
    ]
    return gpd.GeoDataFrame(
        {"id_cours": lignes["id_cours"].to_numpy()[indices]},
        geometry=points,
        crs=cours_eau.crs,
    )

def extraire_contacts(polygones: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    
    limites_classes = polygones.dissolve(by="classe_roc").boundary
    toutes_les_limites = unary_union(list(limites_classes))
    limite_exterieure = unary_union(list(polygones.geometry)).boundary
    contacts = toutes_les_limites.difference(limite_exterieure)

    if contacts.is_empty:
        return gpd.GeoDataFrame(
            {"longueur_m": []}, geometry=gpd.GeoSeries([], crs=polygones.crs)
        )

    lignes = gpd.GeoSeries([contacts], crs=polygones.crs).explode(index_parts=False)
    lignes = lignes[lignes.geom_type == "LineString"].reset_index(drop=True)
    return gpd.GeoDataFrame({"longueur_m": lignes.length}, geometry=lignes)

def comparer_distances(
    knickpoints: gpd.GeoDataFrame,
    points_hasard: gpd.GeoDataFrame,
    cible: gpd.GeoDataFrame,
    nom_cible: str = "contacts",
) -> dict:
    
    if knickpoints.empty or points_hasard.empty or cible.empty:
        raise ValueError("knickpoints, points_hasard et cible ne doivent pas etre vides")
    if not (knickpoints.crs == points_hasard.crs == cible.crs):
        raise ValueError("les trois couches doivent avoir le meme systeme de coordonnees")

    geometrie_cible = unary_union(list(cible.geometry))
    dist_kp = knickpoints.geometry.distance(geometrie_cible).to_numpy()
    dist_hasard = points_hasard.geometry.distance(geometrie_cible).to_numpy()

    return {
        "cible": nom_cible,
        "n_kp": int(len(dist_kp)),
        "n_hasard": int(len(dist_hasard)),
        "moy_kp_m": float(np.mean(dist_kp)),
        "med_kp_m": float(np.median(dist_kp)),
        "moy_hasard_m": float(np.mean(dist_hasard)),
        "med_hasard_m": float(np.median(dist_hasard)),
    }