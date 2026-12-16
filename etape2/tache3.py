#Téva le BOSS ULTIME DE L'UNIVERS ENTIER 
#Ecrire une fonction qui calcule la distance de contact géologique le plus proche (en réalisant un cercle)
#Renvoit la classe de roche ou est situé le knickpoint, la distance et la lithologie de la limite de contact géologique le plus proche


#def plotdz(self, z, distance=None, ax=None, dunit: str = 'm', doffset: float = 0,
               scalex=True, scaley=True, **kwargs):
        """Plot a node attribute list against upstream distance

        Parameters
        ----------
        z: GridObject, np.ndarray
          The node attribute list that will be plotted on the y axis

        distance: GridObject, np.ndarray
          The node attribute list that will be plotted on the x axis

        ax: matplotlib.axes.Axes, optional
            The axes in which to plot the StreamObject. If no axes are
            given, the current axes are used.

        dunit: str, optional
            The unit to plot the upstream distance. Should be either
            'm' for meters or 'km' for kilometers.

        doffset: float, optional
            An offset to be applied to the upstream distance.
            `doffset` should be in the units specified by `dunit`.

        scalex: bool, optional
            Autoscale the x-axis limits. Defaults to `True`. If the
            x-axis limits have been set manually with `set_xlim`, the
            autoscaling will not be applied regardless of the value of
            `scalex`.

        scaley: bool, optional
            Autoscale the y-axis limits. Defaults to `True`. If the
            y-axis limits have been set manually with `set_ylim`, the
            autoscaling will not be applied regardless of the value of
            `scaley`.

        **kwargs
            Additional keyword arguments are forwarded to LineCollection

        Returns
        -------
        matplotlib.axes.Axes
            The axes into which the plot as been added

        Raises
        ------
        ValueError
            If `dunit` is not one of 'm' or 'km'.

        """

        if ax is None:
            ax = plt.gca()
        z = self.ezgetnal(z)

        if distance is None:
            distance = self.upstream_distance()

        dist = self.ezgetnal(distance)

        if dunit == 'km':
            dist /= 1000
        elif dunit != 'm':
            raise ValueError("dunit must be one of 'm' or 'km'")

        dist += doffset

        collection = LineCollection(self.xy((dist, z)), **kwargs)
        ax.add_collection(collection)
        ax.autoscale_view(scalex=scalex, scaley=scaley)
        return ax
    
    
    
    
    
##

"""
Projet géologie : knickpoints (ruptures de pente) et distance aux contacts lithologiques.

Chaîne de traitement :
  MNT (.tif/.asc)  --PyTopoToolbox-->  réseau hydro (StreamObject)
  --> profil en long --> knickpoints --> GeoDataFrame --> clip par bassins
  --> distance au contact lithologique le plus proche --> shapefile

Les 3 "mondes" de formats à ne pas mélanger :
  1) RASTER / TopoToolbox : GridObject (MNT), FlowObject (sens d'écoulement),
     StreamObject (réseau = liste de NOEUDS identifiés par (ligne, colonne) de pixel)
  2) GeoPandas : GeoDataFrame (tableau + colonne 'geometry'), GeoSeries (juste la colonne geometry)
  3) Fichiers : .shp (shapefile) <-> GeoDataFrame via gpd.read_file() / gdf.to_file()
Le pont entre 1) et 2) = transformer (ligne, colonne) en coordonnées (x, y) avec
l'affine du raster (rasterio.transform.xy), puis créer des Points shapely.
"""

import numpy as np
import geopandas as gpd
import rasterio
from rasterio.transform import xy
from shapely.geometry import Point
from shapely.ops import nearest_points
import topotoolbox as tt


# ---------------------------------------------------------------------------
# ÉTAPE 1 : extraire les cours d'eau principaux (monde TopoToolbox)
# ---------------------------------------------------------------------------
def extraire_cours_principaux(chemin_mnt, seuil_pixels=1000):
    """Lit le MNT et construit le réseau hydrographique.

    seuil_pixels : un pixel devient "cours d'eau" si au moins ce nombre de pixels
                   draine vers lui (aire drainée). Plus petit = plus de petits cours d'eau.
    """
    dem = tt.read_tif(chemin_mnt)                 # GridObject = le MNT sous forme de raster
    fd = tt.FlowObject(dem)                       # FlowObject = direction d'écoulement de chaque pixel
    s = tt.StreamObject(fd, threshold=seuil_pixels, units="pixels")  # réseau hydro

    # TopoToolbox ne garde pas toujours la géoréférence au format "geopandas".
    # On la relit avec rasterio : 'transform' sait passer de (ligne, col) à (x, y)
    with rasterio.open(chemin_mnt) as src:
        transform, crs = src.transform, src.crs   # crs attendu : Lambert 93 (EPSG:2154)
    return dem, s, transform, crs


# ---------------------------------------------------------------------------
# ÉTAPE 2 : profil en long (altitude en fonction de la distance)
# ---------------------------------------------------------------------------
def calculer_profil(s, dem):
    """Retourne (z, d) : altitude et distance de chaque noeud du réseau.

    Chaque noeud du StreamObject a une altitude (lue dans le MNT) et une distance
    le long du cours d'eau. Pour tracer : s.plotdz(z, d) (la fonction de ta prof).
    """
    z = np.asarray(s.ezgetnal(dem), dtype=float)       # altitude de chaque noeud (lue dans le MNT)
    d = np.asarray(s.upstream_distance(), dtype=float) # distance le long du chenal (m)
    return z, d


# ---------------------------------------------------------------------------
# ÉTAPE 3 : trouver les knickpoints
# ---------------------------------------------------------------------------
def trouver_knickpoints(s, z, d, percentile_pente=99):
    """Knickpoint = tronçon dont la pente fait partie des plus fortes du réseau.

    Méthode simple (à affiner) : on calcule la pente de chaque tronçon (arête du réseau),
    puis on garde ceux dont la pente dépasse le percentile choisi.
    PyTopoToolbox propose aussi un "knickpointfinder" avec une tolérance verticale en mètres
    (c'est ce que ton flowchart appelle tolerance_m) : vérifie avec help(tt.StreamObject).
    Si elle existe dans ta version, utilise-la à la place de cette fonction.

    Retourne les indices des noeuds knickpoints.
    """
    amont = np.asarray(s.source)     # noeud de départ de chaque tronçon
    aval = np.asarray(s.target)      # noeud d'arrivée de chaque tronçon
    dz = z[amont] - z[aval]                      # dénivelé du tronçon
    dx = np.abs(d[amont] - d[aval])              # longueur du tronçon
    pente = np.divide(dz, dx, out=np.zeros_like(dz), where=dx > 0)

    seuil = np.nanpercentile(pente, percentile_pente)
    return np.unique(amont[pente >= seuil])


# ---------------------------------------------------------------------------
# ÉTAPE 4 : pont TopoToolbox -> GeoPandas (noeuds -> points géoréférencés)
# ---------------------------------------------------------------------------
def noeuds_vers_geodataframe(s, indices, z, transform, crs):
    """Transforme des noeuds du StreamObject en GeoDataFrame de Points."""
    lignes, colonnes = s.node_indices                 # position pixel de chaque noeud
    lignes, colonnes = np.asarray(lignes)[indices], np.asarray(colonnes)[indices]
    xs, ys = xy(transform, lignes, colonnes)          # (ligne, col) -> coordonnées réelles (m)
    return gpd.GeoDataFrame(
        {"z": z[indices]},
        geometry=[Point(x, y) for x, y in zip(xs, ys)],
        crs=crs,
    )


# ---------------------------------------------------------------------------
# ÉTAPE 5 : ne garder que les knickpoints des bassins versants
# ---------------------------------------------------------------------------
def associer_aux_bassins(points, chemin_bassins):
    """Garde les points situés dans un bassin, et ajoute les attributs du bassin.

    Le shapefile des bassins vient de ton groupe : on le lit simplement.
    """
    bassins = gpd.read_file(chemin_bassins).to_crs(points.crs)   # même système de coordonnées !
    res = gpd.sjoin(points, bassins, how="inner", predicate="within")
    return res.drop(columns="index_right").reset_index(drop=True)


# ---------------------------------------------------------------------------
# ÉTAPE 6 : distance au contact lithologique le plus proche + roches de part et d'autre
# ---------------------------------------------------------------------------
def calculer_distance_contacts(knickpoints, geol, col_litho, eps=1.0):
    """Pour chaque knickpoint :
       - roche sur laquelle il se trouve
       - distance (m) au contact lithologique le plus proche
       - roche de l'autre côté de ce contact

    knickpoints : GeoDataFrame de points
    geol        : GeoDataFrame des polygones géologiques (donné par l'autre groupe)
    col_litho   : nom de la colonne qui contient le type de roche (cf. geol.columns)
    eps         : tolérance (m) pour dire qu'un polygone "touche" le point de contact
    """
    geol = geol.to_crs(knickpoints.crs).reset_index(drop=True)

    # Les contacts = les frontières des polygones. .boundary renvoie une GeoSeries
    # (c'est le "S" de ta prof : une simple colonne de géométries, ici des lignes).
    frontieres = geol.boundary

    dist_min, roche_kp, roche_autre = [], [], []
    for pt in knickpoints.geometry:
        # --- Équivalent de s.distance(point) de ta prof : une distance par frontière ---
        distances = frontieres.distance(pt)
        i = distances.idxmin()              # équivalent de df[df['S'] == df['S'].min()] (ligne du minimum)
        dist_min.append(distances.loc[i])

        # --- Roche sous le knickpoint ---
        sous = geol[geol.contains(pt)]
        idx_sous = sous.index[0] if len(sous) else None
        roche_kp.append(sous[col_litho].iloc[0] if len(sous) else None)

        # --- Point exact du contact le plus proche, puis roche(s) de l'autre côté ---
        p_contact = nearest_points(frontieres.loc[i], pt)[0]
        voisins = geol[geol.distance(p_contact) <= eps]
        voisins = voisins[voisins.index != idx_sous]
        roche_autre.append(", ".join(sorted(set(voisins[col_litho].astype(str)))) or None)

    res = knickpoints.copy()
    # Noms <= 10 caractères : obligatoire pour le format shapefile
    res["dist_m"] = dist_min
    res["roche_kp"] = roche_kp
    res["roche_aut"] = roche_autre
    return res


# ---------------------------------------------------------------------------
# PROGRAMME PRINCIPAL (adapter les chemins)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    MNT = "mnt_assemble.tif"
    BASSINS = "bassins_versants.shp"
    GEOLOGIE = "GEO050K_HARM_064.shp"
    COL_LITHO = "DESCR"            # à vérifier avec print(geol.columns)

    dem, s, transform, crs = extraire_cours_principaux(MNT, seuil_pixels=1000)
    z, d = calculer_profil(s, dem)
    idx = trouver_knickpoints(s, z, d, percentile_pente=99)
    kp = noeuds_vers_geodataframe(s, idx, z, transform, crs)
    kp = associer_aux_bassins(kp, BASSINS)

    geol = gpd.read_file(GEOLOGIE)
    kp = calculer_distance_contacts(kp, geol, COL_LITHO)

    kp.to_file("knickpoints.shp")   # export shapefile
    print(kp.head())









