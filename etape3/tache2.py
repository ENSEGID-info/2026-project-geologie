#Mathis


#fonction distance d'un point à une ligne
# ( avec failles restreintes aux bassins qui provient d'Adrien)

import geopandas as gpd


def distance_k_proche(knickpoints_contact, failles_triees):
    if knickpoints_contact.crs is None or failles_triees.crs is None:
        raise ValueError("Les systèmes de coordonnées doivent être définis.")

    failles_triees = failles_triees.to_crs(knickpoints_contact.crs)
    ensemble_failles = failles_triees.geometry.union_all()

    distances_m = knickpoints_contact.geometry.distance(ensemble_failles)
    distances_m.name = "distance_faille_m"
    return distances_m


#Cours d'eau restreint aux bassins
import geopandas as gpd


def cours_eau_du_bassin(cours_eau, bassin):
    """Garde uniquement les cours d'eau situés dans le bassin."""
    if cours_eau.crs is None or bassin.crs is None:
        raise ValueError("Les systèmes de coordonnées doivent être définis.")

    # Même système de coordonnées (Lambert 93)
    cours_eau = cours_eau.to_crs(bassin.crs)

    # Découpe : les lignes qui dépassent sont coupées au contour du bassin
    return gpd.clip(cours_eau, bassin)

# utilisation de la fonction à chaque bassin
# nom fichier à changer avec les vrais
cours_eau_france = gpd.read_file("cours_eau_france.shp")
bassin_aspe = gpd.read_file("bassin_aspe.shp")
bassin_ossau = gpd.read_file("bassin_ossau.shp")

cours_aspe = cours_eau_du_bassin(cours_eau_france, bassin_aspe)
cours_ossau = cours_eau_du_bassin(cours_eau_france, bassin_ossau)
    
# point aléatoires tirés le long des cours d'eau
import numpy as np
import geopandas as gpd


def points_aleatoires_cours_eau(cours_eau, n, graine=42):
    """Tire n points au hasard le long des lignes de cours d'eau."""
    rng = np.random.default_rng(graine)
    lignes = cours_eau.geometry.reset_index(drop=True)
    longueurs = lignes.length.to_numpy()

    # Choix d'une ligne, proportionnel à sa longueur
    indices = rng.choice(len(lignes), size=n, p=longueurs / longueurs.sum())
    # Position aléatoire (en m) le long de la ligne choisie
    positions = rng.uniform(0, longueurs[indices])

    points = [lignes[i].interpolate(d) for i, d in zip(indices, positions)]
    return gpd.GeoSeries(points, crs=cours_eau.crs)

# test statistique 
def test_knickpoints_vs_aleatoire(knickpoints, failles_triees, cours_eau,
                                  n_tirages=1000, graine=42):
    """Les knickpoints sont-ils plus proches des failles que des points
    pris au hasard le long des cours d'eau ?"""
    # Distances observées (en m)
    d_obs = distance_k_proche(knickpoints, failles_triees)
    moyenne_obs = d_obs.mean()

    ensemble_failles = failles_triees.to_crs(knickpoints.crs).geometry.union_all()
    cours_eau = cours_eau.to_crs(knickpoints.crs)

    # Simulations : à chaque tirage, autant de points que de knickpoints
    moyennes_sim = np.empty(n_tirages)
    for i in range(n_tirages):
        pts = points_aleatoires_cours_eau(cours_eau, len(knickpoints),
                                          graine=graine + i)
        moyennes_sim[i] = pts.distance(ensemble_failles).mean()

    # p-value : part des tirages aussi proches ou plus proches que les knickpoints
    p_value = (np.sum(moyennes_sim <= moyenne_obs) + 1) / (n_tirages + 1)

    return {
        "moyenne_knickpoints_m": moyenne_obs,
        "moyenne_aleatoire_m": moyennes_sim.mean(),
        "p_value": p_value,}
# appeler le test

res_toutes = test_knickpoints_vs_aleatoire(knicks_aspe, failles_aspe, cours_aspe)

#Diagramme en rose 

def orientations_lignes(gdf):
    """Orientation (0 à 180°, depuis le nord) et longueur de chaque segment."""
    angles, longueurs = [], []
    for geom in gdf.explode(index_parts=False).geometry:
        xy = np.array(geom.coords)
        dx, dy = np.diff(xy[:, 0]), np.diff(xy[:, 1])
        # azimut depuis le nord ; % 180 car une ligne n'a pas de sens
        angles.append(np.degrees(np.arctan2(dx, dy)) % 180)
        longueurs.append(np.hypot(dx, dy))
    return np.concatenate(angles), np.concatenate(longueurs)


def diagramme_en_rose(failles, cours_eau, titre="Orientations", pas=10):
    """Rose des orientations des failles et des cours d'eau (pondérée par la longueur)."""
    bords = np.arange(0, 180 + pas, pas)
    largeur = np.radians(pas)

    fig, axes = plt.subplots(1, 2, subplot_kw={"projection": "polar"},
                             figsize=(10, 5))
    for ax, gdf, nom in zip(axes, [failles, cours_eau], ["Failles", "Cours d'eau"]):
        angles, longueurs = orientations_lignes(gdf)
        poids, _ = np.histogram(angles, bins=bords, weights=longueurs)
        poids = poids / poids.sum()          # part de la longueur totale
        centres = np.radians(bords[:-1] + pas / 2)

        # On dessine aussi à +180° pour que la rose soit symétrique
        ax.bar(centres, poids, width=largeur, edgecolor="black")
        ax.bar(centres + np.pi, poids, width=largeur, edgecolor="black")
        ax.set_theta_zero_location("N")      # 0° en haut = nord
        ax.set_theta_direction(-1)           # sens horaire
        ax.set_title(nom)
    fig.suptitle(titre)
    return fig

# utilisation

fig = diagramme_en_rose(failles_aspe, cours_aspe, "Bassin de l'Aspe")
fig.savefig("rose_aspe.png", dpi=150)

