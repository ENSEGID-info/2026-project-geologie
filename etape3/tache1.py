#Adrien
"""
Longueur des failles / chevauchements et densité de failles (km/km²)
pour les bassins versants d'Ossau et de Haute-Soule.

Sortie : un tableau par bassin (les deux tableaux sur une même feuille Excel), avec deux colonnes
    - longueur (km)
    - densité (km/km²)
et trois lignes : failles (CODE 1-2), chevauchements (CODE 3-4), total.

Dépendances : geopandas, pandas, openpyxl (export Excel)

Usage : renseigner les trois chemins ci-dessous, puis lancer le script.
"""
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


# ============ À MODIFIER : vos chemins d'accès ============
abassins = r"H:\TD_info\donnes\Failles\Donnees_Projets_Info_1A\Bassins versants\bassins_versants.shp"
afailles = r"H:\TD_info\donnes\Failles\Donnees_Projets_Info_1A\CartesGeol\CartesGeol\France\GEO050K_HARM_064\Failles données\GEO050K_HARM_064_L_STRUCT_2154.shp"
CHEMIN_SORTIE = r"H:\TD_info\resultats_failles.xlsx"   # un FICHIER .xlsx, pas un dossier
# =========================================================================


def main():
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

    # Export Excel : les deux tableaux sur la même feuille
    with pd.ExcelWriter(CHEMIN_SORTIE, engine="openpyxl") as w:
        ligne = 0
        for titre, t in resultats.items():
            pd.DataFrame([[titre]]).to_excel(w, sheet_name="Failles", startrow=ligne,
                                             header=False, index=False)
            t.round(3).to_excel(w, sheet_name="Failles", startrow=ligne + 1)
            ligne += len(t) + 4
        ws = w.sheets["Failles"]
        ws.column_dimensions["A"].width = 34
        ws.column_dimensions["B"].width = 16
        ws.column_dimensions["C"].width = 18
    print(f"\nRésultats enregistrés : {CHEMIN_SORTIE}")


if __name__ == "__main__":
    main()

