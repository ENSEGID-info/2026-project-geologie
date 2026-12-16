#Lucile D
import geopandas as gpd
import pandas as pd


from pathlib import Path

import numpy as np
import rasterio
from rasterio.merge import merge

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


"""
    Assemble les dalles RGE ALTI 5 m (IGN, format ASCII .asc) en un MNT unique.

Entrée  : dossier contenant les dalles .asc (sous-dossiers acceptés)
Sortie  : MNT assemblé (tableau numpy + géoréférencement) et, en option,
          un GeoTIFF (.tif) enregistré sur le disque.

Dépendance : rasterio  ->  conda install -c conda-forge rasterio
"""


# Valeur "sans donnée" utilisée par le RGE ALTI (NODATA_value dans l'en-tête .asc)
NODATA_RGE_ALTI = -99999.0
# Lambert-93 : système de projection du RGE ALTI en métropole
CRS_RGE_ALTI = "EPSG:2154"



def assembler_mnt(
    dossier_dalles,
    fichier_sortie,
    motif="*.asc",
    crs=CRS_RGE_ALTI,
    nodata=NODATA_RGE_ALTI,
    emprise=None,
    recursif=True,
    ):
    
    """
    Paramètres
    ----------
    dossier_dalles : str | Path
        Dossier contenant les dalles .asc.
        
    fichier_sortie : str | Path | None
        Chemin d'un GeoTIFF à écrire (ex. "MNT_assemble.tif"). Si None,
        le MNT n'est pas enregistré sur le disque.
        
    motif : str
        Motif de recherche des fichiers (défaut "*.asc").
        
    crs : str
        Système de coordonnées à attribuer (défaut Lambert-93, EPSG:2154).
        Utile car les .asc ne contiennent généralement pas d'info de projection.
        Pour l'outre-mer, adapter (ex. "EPSG:2975" pour La Réunion).
        
    nodata : float
        Valeur "sans donnée" des dalles.
        
    emprise : tuple | None
        (xmin, ymin, xmax, ymax) pour limiter l'assemblage à une zone.
        
    recursif : bool
        Cherche aussi dans les sous-dossiers (défaut True).

    Retour
    ------
    mnt : numpy.ndarray (float32, 2D)
        Altitudes du MNT assemblé (np.nan là où il n'y a pas de donnée).
    transform : affine.Affine
        Transformation affine (géoréférencement) du MNT.
    profil : dict
        Profil rasterio, directement réutilisable pour écrire un raster.
    """
    dossier_dalles = Path(dossier_dalles)
    if not dossier_dalles.is_dir():
        raise FileNotFoundError(f"Dossier introuvable : {dossier_dalles}")

    # 1. Liste des dalles
    recherche = dossier_dalles.rglob if recursif else dossier_dalles.glob
    fichiers = sorted(recherche(motif))
    if not fichiers:
        raise FileNotFoundError(f"Aucun fichier '{motif}' dans {dossier_dalles}")
    print(f"{len(fichiers)} dalle(s) trouvée(s).")

    # 2. Ouverture des dalles et vérification de la résolution
    sources = [rasterio.open(f) for f in fichiers]
    try:
        resolutions = {(round(abs(s.res[0]), 6), round(abs(s.res[1]), 6)) for s in sources}
        if len(resolutions) > 1:
            print(f"Attention : résolutions différentes détectées : {resolutions}")

    # 3. Assemblage (mosaïque)
        mosaique, transform = merge(
            sources,
            bounds=emprise,
            nodata=nodata,
            dtype="float32",
        )
    finally:
        for s in sources:
            s.close()

    # 4. Mise en forme : tableau 2D, nodata -> NaN
    mnt = mosaique[0].astype("float32")
    mnt[mnt == nodata] = np.nan

    profil = {
        "driver": "GTiff",
        "height": mnt.shape[0],
        "width": mnt.shape[1],
        "count": 1,
        "dtype": "float32",
        "crs": crs,
        "transform": transform,
        "nodata": nodata,
        "compress": "lzw",
        "tiled": True,
    }

    # 5. Écriture optionnelle du GeoTIFF
    if fichier_sortie != r"H:\TD_info\donnees":
        fichier_sortie = Path(fichier_sortie)
        fichier_sortie.parent.mkdir(parents=True, exist_ok=True)
        a_ecrire = np.where(np.isnan(mnt), nodata, mnt).astype("float32")
        with rasterio.open(fichier_sortie, "w", **profil) as dst:
            dst.write(a_ecrire, 1)
        print(f"MNT enregistré : {fichier_sortie}")

    print(
        f"MNT assemblé : {mnt.shape[1]} x {mnt.shape[0]} pixels | "
        f"Z min = {np.nanmin(mnt):.1f} m | Z max = {np.nanmax(mnt):.1f} m"  
        )

    return mnt, transform, profil 


assembler_mnt(r"C:\Users\ldesagher\Downloads\DEM\DEM\RGEALTI_2-0_5M_ASC_LAMB93-IGN69_D064_2021-04-19\RGEALTI\1_DONNEES_LIVRAISON_2021-10-00009\RGEALTI_MNT_5M_ASC_LAMB93_IGN69_D064", r"H:\TD_info\donnees")