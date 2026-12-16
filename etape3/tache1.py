#Adrien
"""
Longueur des failles / chevauchements et densité de failles (km/km²)
pour les bassins versants d'Ossau et de Haute-Soule.

Sortie : un tableau par bassin, avec deux colonnes
    - longueur (km)
    - densité (km/km²)
et trois lignes : failles (CODE 1-2), chevauchements (CODE 3-4), total.

Dépendances : geopandas, pandas, openpyxl (export Excel)

Usage :
    python densite_failles_bassins.py bassins_versants.shp failles.shp
    python densite_failles_bassins.py bassins_versants.shp failles.shp --sortie resultats.xlsx
"""
import argparse
import sys

import geopandas as gpd
import pandas as pd

CRS_METRIQUE = "EPSG:2154"          # Lambert-93 (les deux couches y sont déjà)
COL_NOM, COL_VALLEE = "nom", "vallee"
# Bassins demandés : {titre du tableau: valeur de la colonne 'vallee'}
BASSINS = {"Bassin versant d'Ossau": "Ossau",
           "Bassin versant de Haute-Soule": "Haute-Soule"}
# CODE de la carte géologique (QML) : 1-2 = failles, 3-4 = chevauchements
TYPES = {"Failles (codes 1-2)": ["1", "2"],
         "Chevauchements (codes 3-4)": ["3", "4"]}


def lire(chemin):
    gdf = gpd.read_file(chemin)
    if gdf.crs is None:
        sys.exit(f"Erreur : pas de système de coordonnées pour {chemin}")
    gdf = gdf[gdf.geometry.notna() & ~gdf.geometry.is_empty].copy()
    gdf["geometry"] = gdf.geometry.make_valid()
    return gdf.to_crs(CRS_METRIQUE)


def tableau_bassin(bassin, failles):
    """bassin : GeoDataFrame (1 ligne). Retourne (DataFrame, surface_km2)."""
    surface = bassin.geometry.area.sum() / 1e6
    # Découpe des failles à la limite du bassin (seules les portions internes comptent)
    d = gpd.clip(failles, bassin.geometry.union_all())
    d = d[d.geom_type.isin(["LineString", "MultiLineString"])]
    d["L_km"] = d.geometry.length / 1000
    lignes = {}
    for nom, codes in TYPES.items():
        lignes[nom] = d.loc[d["CODE"].astype(str).isin(codes), "L_km"].sum()
    lignes["Total failles + chevauchements"] = sum(lignes.values())
    t = pd.DataFrame({"Longueur (km)": lignes})
    t["Densité (km/km²)"] = t["Longueur (km)"] / surface
    return t, surface

abassins = r"H:\TD_info\donnes\Failles\Donnees_Projets_Info_1A\Bassins versants\bassins_versants.shp"
afailles = r"H:\TD_info\donnes\Failles\Donnees_Projets_Info_1A\CartesGeol\CartesGeol\France\GEO050K_HARM_064\Failles données\GEO050K_HARM_064_L_STRUCT_2154.shp"
CHEMIN_SORTIE  = r"H:\TD_info\tableau_failles.xlsx"

def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("bassins")
    p.add_argument("failles")
    p.add_argument("--sortie", help="Fichier .xlsx (un onglet par bassin) ou .csv (préfixé)")
    a = p.parse_args()

    bassins, failles = lire(abassins), lire(afailles)
    failles = failles[["CODE", "geometry"]]
    resultats = {}
    for titre, vallee in BASSINS.items():
        b = bassins[bassins[COL_VALLEE] == vallee]
        if b.empty:
            sys.exit(f"Bassin '{vallee}' introuvable. Valeurs : {bassins[COL_VALLEE].tolist()}")
        t, surf = tableau_bassin(b, failles)
        resultats[titre] = t
        print(f"\n{titre}  (surface : {surf:.2f} km²)")
        print(t.round(3).to_string(float_format=lambda x: f"{x:.3f}"))

    if a.sortie:
        if a.sortie.lower().endswith(".xlsx"):
            with pd.ExcelWriter(a.sortie) as w:
                for titre, t in resultats.items():
                    t.round(3).to_excel(w, sheet_name=titre.replace("Bassin versant ", "")
                                        .replace("d'", "").replace("de ", "")[:31])
        else:
            for titre, t in resultats.items():
                t.round(3).to_csv(f"{titre}_{CHEMIN_SORTIE}", sep=";", decimal=",")
        print(f"\nRésultats enregistrés : {CHEMIN_SORTIE}")


if __name__ == "__main__":
    main()
