import geopandas as gpd
import pandas as pd

import numpy as np

import subprocess
from pathlib import Path

# ==========================================================
# CHARGEMENT DES DONNEES
# ==========================================================

# Communes précises : utilisées pour les calculs géographiques
communes_precis = gpd.read_file(
    "donnees/communes_64_65.gpkg",
    layer="communes_precis"
)

# Communes simplifiées : utilisées pour la cartographie
communes_simplifiees = gpd.read_file(
    "donnees/communes_64_65.gpkg",
    layer="communes"
)

# Vérification des CRS
print("CRS précis :", communes_precis.crs)
print("CRS simplifié :", communes_simplifiees.crs)

coeur = gpd.read_file(
    "donnees/pnp_coeur.geojson"
).to_crs(communes_precis.crs)

aire = gpd.read_file(
    "donnees/pnp_aire_adhesion.geojson"
).to_crs(communes_precis.crs)

# Union des géométries
geom_coeur = coeur.geometry.union_all()
geom_aire = aire.geometry.union_all()

# Union des communes
geom_communes = communes_precis.geometry.union_all()

# Calcul des intersections
communes_precis["surface_coeur_m2"] = (
    communes_precis.geometry.intersection(geom_coeur).area
)

communes_precis["surface_aire_m2"] = (
    communes_precis.geometry.intersection(geom_aire).area
)

communes_precis["part_coeur_pct"] = (
    communes_precis["surface_coeur_m2"]
    / communes_precis.geometry.area
    * 100
)

communes_precis["part_aire_pct"] = (
    communes_precis["surface_aire_m2"]
    / communes_precis.geometry.area
    * 100
)

# ==========================================================
# 1. COMMUNES AVEC UNE SURFACE POSITIVE DANS LE COEUR
# ==========================================================

communes_coeur = communes_precis[
    communes_precis["surface_coeur_m2"] > 0
]

communes_aire = communes_precis[
    communes_precis["surface_aire_m2"] > 0
]

print("Communes ayant une surface dans le cœur :",
      len(communes_coeur))

print("Communes ayant une surface dans l'aire :",
      len(communes_aire))


# ==========================================================
# 2. INTERSECTIONS TRES FAIBLES
# ==========================================================

print("\nIntersections les plus faibles avec le cœur :")

print(
    communes_coeur.sort_values("surface_coeur_m2")[
        [
            "code_insee",
            "nom",
            "surface_coeur_m2",
            "part_coeur_pct"
        ]
    ].head(20).to_string(
        index=False,
        float_format=lambda x: f"{x:.10f}"
    )
)


# ==========================================================
# 3. CONTROLE DE COUVERTURE DU COEUR
# ==========================================================

coeur_non_couvert = geom_coeur.difference(
    geom_communes
)

print("\nSurface du cœur non couverte par les communes :")
print(
    coeur_non_couvert.area / 1_000_000,
    "km²"
)


# ==========================================================
# 4. CONTROLE DE SUPERPOSITION COEUR / AIRE
# ==========================================================

intersection_coeur_aire = geom_coeur.intersection(
    geom_aire
)

print("\nSuperficie commune entre cœur et aire :")
print(
    intersection_coeur_aire.area / 1_000_000,
    "km²"
)


# ==========================================================
# 5. DISTRIBUTION DES PARTS DU COEUR
# ==========================================================

print("\nDistribution des parts du cœur :")

print(
    communes_coeur["part_coeur_pct"].describe(
        percentiles=[0.01, 0.05, 0.10, 0.25, 0.50, 0.75, 0.90]
    )
)


# ==========================================================
# 6. TEST DE SEUILS
# ==========================================================

seuils_m2 = [0, 1, 100, 1000, 10000, 100000]

print("\nNombre de communes selon le seuil d'intersection :")

for seuil in seuils_m2:

    nombre = (
        communes_precis["surface_coeur_m2"] > seuil
    ).sum()

    print(
        f"Surface dans le cœur > {seuil} m² : "
        f"{nombre} communes"
    )


print('''
# ==========================================================
# 7. SURFACE DANS L'ENSEMBLE DU PARC
# ==========================================================
''')

geom_parc = geom_coeur.union(geom_aire)

communes_precis["surface_parc_m2"] = (
    communes_precis.geometry.intersection(geom_parc).area
)

print("\nSélection selon la surface dans le Parc :")

for seuil in [0, 1, 100, 1000, 10000]:

    nombre = (
        communes_precis["surface_parc_m2"] > seuil
    ).sum()

    print(
        f"Surface dans le Parc > {seuil} m² : "
        f"{nombre} communes"
    )

# Communes retenues avec notre seuil
selection_finale = communes_precis[
    communes_precis["surface_parc_m2"] > 100
].copy()

print(
    "\nNombre de communes retenues avec le seuil de 100 m² :",
    len(selection_finale)
)


print('''
# ==========================================================
# 8. ANALYSE DES INTERSECTIONS FAIBLES
# ==========================================================
''')

communes_precis["surface_parc_m2"] = (
    communes_precis.geometry.intersection(geom_parc).area
)

# Communes dont l'intersection est comprise
# entre 100 et 1000 m²
intersections_faibles = communes_precis[
    (communes_precis["surface_parc_m2"] > 100)
    & (communes_precis["surface_parc_m2"] <= 1000)
].copy()

intersections_faibles = intersections_faibles.sort_values(
    "surface_parc_m2"
)

print("\nCommunes entre 100 et 1000 m² :")

print(
    intersections_faibles[
        ["code_insee", "nom", "surface_parc_m2"]
    ].to_string(index=False)
)

print("""
# ==========================================================
# 9. CONSTRUCTION DU JEU DE DONNEES CARTOGRAPHIQUE
# ==========================================================
""")
# 1. Calcul des surfaces sur les géométries précises

communes_precis["surface_totale_m2"] = (
    communes_precis.geometry.area
)

communes_precis["surface_coeur_m2"] = (
    communes_precis.geometry.intersection(geom_coeur).area
)

communes_precis["surface_parc_m2"] = (
    communes_precis.geometry.intersection(geom_parc).area
)

# 2. Calcul de la part du cœur dans chaque commune

communes_precis["part_coeur_pct"] = (
    communes_precis["surface_coeur_m2"]
    / communes_precis["surface_totale_m2"]
    * 100
)

# 3. Sélection des communes

seuil = 1000

communes_selection = communes_precis[
    communes_precis["surface_parc_m2"] > seuil
].copy()

# 4. Préparation des indicateurs géographiques

indicateurs = communes_selection[
    [
        "code_insee",
        "surface_totale_m2",
        "surface_coeur_m2",
        "surface_parc_m2",
        "part_coeur_pct"
    ]
].copy()

indicateurs["surface_totale_km2"] = (
    indicateurs["surface_totale_m2"] / 1_000_000
)

indicateurs["surface_coeur_km2"] = (
    indicateurs["surface_coeur_m2"] / 1_000_000
)

# 5. Récupération des communes simplifiées
# avec leurs informations démographiques

communes_finales = communes_simplifiees[
    [
        "code_insee",
        "nom",
        "departement",
        "population",
        "date_population",
        "surface_km2",
        "geometry"
    ]
].copy()

# 6. Jointure des indicateurs géographiques

communes_finales = communes_finales.merge(
    indicateurs,
    on="code_insee",
    how="inner",
    validate="one_to_one"
)

# 7. Contrôles finaux

print("\nNombre de communes :", len(communes_finales))

print("\nChamps disponibles :")
print(communes_finales.columns.tolist())

print("\nValeurs manquantes :")
print(communes_finales.isna().sum())

print("\nStatistiques de la part du cœur :")
print(communes_finales["part_coeur_pct"].describe())

print("\nAperçu du jeu de données :")
print(
    communes_finales[
        [
            "code_insee",
            "nom",
            "population",
            "surface_km2",
            "surface_coeur_km2",
            "part_coeur_pct"
        ]
    ].head(10)
)

print("""
# ==========================================================
# 10. ANALYSE STATISTIQUE DES INDICATEURS
# ==========================================================
""")

# ----------------------------------------------------------
# A. DISTRIBUTION DE LA POPULATION
# ----------------------------------------------------------

print("\nDISTRIBUTION DE LA POPULATION")

print(
    communes_finales["population"].describe(
        percentiles=[0.10, 0.25, 0.50, 0.75, 0.90]
    )
)

print("\nLes 10 communes les plus peuplées :")

print(
    communes_finales.sort_values(
        "population", ascending=False
    )[
        ["nom", "departement", "population"]
    ].head(10).to_string(index=False)
)

print("\nLes 10 communes les moins peuplées :")

print(
    communes_finales.sort_values(
        "population"
    )[
        ["nom", "departement", "population"]
    ].head(10).to_string(index=False)
)


# ----------------------------------------------------------
# B. DISTRIBUTION DE LA PART DU COEUR
# ----------------------------------------------------------

print("\nDISTRIBUTION DE LA PART DU COEUR")

# On conserve uniquement les communes ayant
# une surface positive dans le coeur.

communes_coeur_positif = communes_finales[
    communes_finales["part_coeur_pct"] > 0
].copy()

print(
    "\nNombre de communes avec une part positive :",
    len(communes_coeur_positif)
)

print("\nStatistiques des parts positives :")

print(
    communes_coeur_positif["part_coeur_pct"].describe(
        percentiles=[0.10, 0.25, 0.50, 0.75, 0.90]
    )
)

print("\nClassement des communes selon leur part du coeur :")

print(
    communes_coeur_positif.sort_values(
        "part_coeur_pct", ascending=False
    )[
        ["nom", "departement", "part_coeur_pct"]
    ].to_string(index=False)
)


# ----------------------------------------------------------
# C. CONTROLES COMPLEMENTAIRES
# ----------------------------------------------------------

print("\nCONTROLES COMPLEMENTAIRES")

print(
    "Population totale des 69 communes :",
    communes_finales["population"].sum()
)

print(
    "Nombre de codes INSEE uniques :",
    communes_finales["code_insee"].nunique()
)

print(
    "Nombre de géométries valides :",
    communes_finales.geometry.is_valid.sum()
)

print(
    "CRS du jeu de données final :",
    communes_finales.crs
)

print("""
# ==========================================================
# 11. PREPARATION DES CLASSES CARTOGRAPHIQUES
# ==========================================================
""")
# Création d'un indicateur destiné uniquement à la carte
# Les intersections de moins de 100 m² sont assimilées
# à une absence d'intersection significative.

communes_finales["part_coeur_carto_pct"] = np.where(
    communes_finales["surface_coeur_m2"] <= 100,
    0,
    communes_finales["part_coeur_pct"]
)

# Définition des classes
bornes = [0, 10, 20, 30, 45, 61]

libelles = [
    "]0 ; 10] %",
    "]10 ; 20] %",
    "]20 ; 30] %",
    "]30 ; 45] %",
    "]45 ; 61] %"
]

# Attribution des classes aux valeurs positives
communes_finales["classe_coeur"] = "0 %"

masque = communes_finales["part_coeur_carto_pct"] > 0

communes_finales.loc[masque, "classe_coeur"] = pd.cut(
    communes_finales.loc[masque, "part_coeur_carto_pct"],
    bins=bornes,
    labels=libelles,
    include_lowest=True
).astype(str)

print("\nRépartition des classes cartographiques :")

print(
    communes_finales["classe_coeur"]
    .value_counts()
    .reindex(["0 %"] + libelles, fill_value=0)
)

print("""
# ==========================================================
# 12. CONTROLE DES DONNEES AVANT EXPORT
# ==========================================================
""")

print("\n--- Contrôle avant export ---")

print("Nombre de communes :", len(communes_finales))
print("CRS actuel :", communes_finales.crs)

print("\nRépartition des départements :")
print(communes_finales["departement"].value_counts())

print("\nChamps disponibles :")
print(communes_finales.columns.tolist())

print("\nTypes des géométries :")
print(communes_finales.geom_type.value_counts())

print("\nGéométries invalides :",
      (~communes_finales.geometry.is_valid).sum())

print("\nValeurs manquantes :")
print(communes_finales.isna().sum())

# ==========================================================
# CONTROLES COMPLEMENTAIRES AVANT EXPORT
# ==========================================================

print("\n--- CONTROLES COMPLEMENTAIRES ---")

# Comparaison des sélections avec le même seuil
# sur les deux tracés communaux

communes_simplifiees["surface_parc_m2"] = (
    communes_simplifiees.geometry
    .intersection(geom_parc).area
)

codes_simplifies = set(
    communes_simplifiees.loc[
        communes_simplifiees["surface_parc_m2"] > seuil,
        "code_insee"
    ]
)

codes_precis = set(
    communes_selection["code_insee"]
)

print("Sélection simplifiée :", len(codes_simplifies))
print("Sélection précise :", len(codes_precis))

print(
    "Communes uniquement simplifiées :",
    sorted(codes_simplifies - codes_precis)
)

print(
    "Communes uniquement précises :",
    sorted(codes_precis - codes_simplifies)
)

# Examiner les plus petites parts positives
# de territoire dans l'ensemble du Parc

communes_precis["part_parc_pct"] = (
    communes_precis["surface_parc_m2"]
    / communes_precis.geometry.area
    * 100
)

print("\nLes 20 plus petites intersections avec le Parc :")

print(
    communes_precis[
        communes_precis["surface_parc_m2"] > 0
    ].sort_values("part_parc_pct")[
        [
            "nom",
            "surface_parc_m2",
            "part_parc_pct"
        ]
    ].head(20).to_string(index=False)
)

# Vérification des taux et des attributs

assert communes_finales["code_insee"].is_unique

assert communes_finales.geometry.is_valid.all()

assert communes_finales["population"].notna().all()

assert (communes_finales["population"] >= 0).all()

assert communes_finales["part_coeur_pct"].between(
    0, 100
).all()

assert communes_finales["classe_coeur"].isin(
    ["0 %"] + libelles
).all()

print(
    "\nPart maximale dans le cœur :",
    communes_finales["part_coeur_pct"].max()
)

print(
    "Dates des populations :",
    communes_finales["date_population"].unique()
)

print("\nTous les contrôles sont validés.")


print("""
# ==========================================================
# 13. PREPARATION DE L'EXPORT GEOJSON
# ==========================================================
""")

# Copie des données finales pour préserver le jeu de travail
communes_export = communes_finales.copy()

# Reprojection en coordonnées géographiques WGS84
communes_export = communes_export.to_crs(epsg=4326)

# Sélection des attributs utiles à la carte
champs_export = [
    "code_insee",
    "nom",
    "departement",
    "population",
    "date_population",
    "surface_km2",
    "surface_coeur_km2",
    "part_coeur_pct",
    "part_coeur_carto_pct",
    "classe_coeur",
    "geometry"
]

communes_export = communes_export[champs_export]

# Export GeoJSON
communes_export.to_file(
    "communes_parc.geojson",
    driver="GeoJSON"
)

print("\n--- Export GeoJSON ---")
print("Nombre de communes :", len(communes_export))
print("CRS export :", communes_export.crs)
print("Fichier créé : communes_parc.geojson")

# Relecture du GeoJSON pour vérifier l'export
verification = gpd.read_file("communes_parc.geojson")

print("\n--- Vérification du GeoJSON ---")
print("Nombre de lignes :", len(verification))
print("CRS :", verification.crs)
print("Colonnes :", verification.columns.tolist())
print("Géométries invalides :", (~verification.geometry.is_valid).sum())

print("""
# ==========================================================
# 14. CREATION DES POINTS REPRESENTATIFS
# ==========================================================
""")

communes = gpd.read_file("communes_parc.geojson")

communes = communes.to_crs(epsg=2154)

points = communes.copy()

points["geometry"] = (
    communes.geometry.representative_point()
)

# Contrôle spatial

controle = points.geometry.within(
    communes.geometry
)

print("\n--- CONTROLE DES POINTS ---")

print("Nombre de communes :", len(communes))
print("Nombre de points :", len(points))
print("Points dans leur commune :", controle.sum())
print("Points hors de leur commune :", (~controle).sum())

assert len(points) == len(communes)
assert controle.all()
assert points["code_insee"].is_unique

# Export des points en WGS84

points = points.to_crs(epsg=4326)

points.to_file(
    "population_communes.geojson",
    driver="GeoJSON",
    index=False
)

# ==========================================================
# 15. CREATION DU GEOPACKAGE MULTICOUCHE
# ==========================================================

GPKG = Path("communes_parc_complet.gpkg")
PMTILES = Path("communes_parc_complet.pmtiles")

COUCHES = {
    "communes": "communes_parc.geojson",
    "population": "population_communes.geojson",
    "coeur": "donnees/pnp_coeur.geojson",
    "aire": "donnees/pnp_aire_adhesion.geojson"
}

# Chaque lancement repart de zéro

for sortie in (GPKG, PMTILES):
    sortie.unlink(missing_ok=True)

print("\n--- CREATION DU GEOPACKAGE ---")

for nom, fichier in COUCHES.items():

    couche = gpd.read_file(fichier)

    couche = couche.to_crs(epsg=4326)

    couche.to_file(
        GPKG,
        layer=nom,
        driver="GPKG",
        index=False
    )

    print(f"Couche {nom} : {len(couche)} entités")

# ==========================================================
# 16. CONVERSION EN PMTILES AVEC GDAL
# ==========================================================

print("\n--- CONVERSION EN PMTILES ---")

subprocess.run([
    "ogr2ogr",
    "-f", "PMTiles",
    str(PMTILES),
    str(GPKG),
    "-dsco", "MINZOOM=6",
    "-dsco", "MAXZOOM=14",
    "-preserve_fid"
], check=True)

print("PMTiles créé avec succès.")

# ==========================================================
# 17. CONTROLE DU TUILAGE
# ==========================================================

codes_origine = set(communes["code_insee"])

nombre_origine = len(codes_origine)

print("\n--- CONTROLE DU TUILAGE ---")

print("Zoom   Communes       Population")

for zoom in range(6, 15):

    communes_z = gpd.read_file(
        PMTILES,
        layer="communes",
        ZOOM_LEVEL=zoom
    )

    population_z = gpd.read_file(
        PMTILES,
        layer="population",
        ZOOM_LEVEL=zoom
    )

    codes_communes = set(communes_z["code_insee"])
    codes_population = set(population_z["code_insee"])

    print(
        f"{zoom:4}   "
        f"{len(codes_communes):3} / {nombre_origine}       "
        f"{len(codes_population):3} / {nombre_origine}"
    )

    assert codes_communes == codes_origine
    assert codes_population == codes_origine

# ==========================================================
# 18. BILAN FINAL
# ==========================================================

print("\n--- BILAN FINAL ---")

print("Nombre de communes :", len(communes))

print(
    "Population totale :",
    communes["population"].sum()
)

print("\nRépartition départementale :")

print(communes["departement"].value_counts())

print("\nRépartition des classes cartographiques :")

print(
    communes["classe_coeur"]
    .value_counts()
    .reindex(["0 %"] + libelles, fill_value=0)
)

print(
    f"\nGeoPackage : {GPKG.stat().st_size / 1024:.1f} Kio"
)

print(
    f"PMTiles : {PMTILES.stat().st_size / 1024:.1f} Kio"
)

print("\nTraitement complet terminé avec succès.")