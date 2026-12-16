#Marie Sarah
import geopandas as gpd
import numpy as np 
import pandas as pd
import matplotlib.pyplot as plt


## 3- Calculer les surfaces et pourcentages par formation et classe.
def calculer_surfaces(geologie_avec_lithologie):
    
   """ Calcule les surfaces et les pourcentages occupés par chaque formation géologique et chaque classe de roche dans le bassin.

    Paramètres
    ----------
    geologie_avec_lithologie : str
        Chemin vers la couche géologique zippée ou le fichier vecteur

    Returns
    -------
    tableau_surfaces : pd.DataFrame
       	Tableau présentant les surfaces en m² et les pourcentages pour chaque formation géologique et classe de roche
    """
    
    geologie=gpd.read_file(geologie_avec_lithologie)
    données=geologie.copy()    #on crée une copie du fichier car on veut rajouter des éléments dans le tableau 
    données = données.rename(columns={"classe_nom": "formation"})
    données["surfaces"]=données.geometry.area #on rajoute à droite une colone surfaces avec les surfaces de chaque formation en m2
    surface_tot=données["surfaces"].sum() #on calcule les surfaces

    
    liste_surfaces_par_formations=données.groupby("formation")["surfaces"].sum() #regroupe les lignes qui ont les mêmes formations et met dans une liste la somme des surfaces de chaque lignese regroupée
    tableau_formations=liste_surfaces_par_formations.reset_index() #met la liste sous forme d'un tableau
    tableau_formations["pourcentage"]=(tableau_formations["surfaces"]/surface_tot)*100 #on rajoute a droite une colonne avec le pourcentage de superficie occupée par chaque formation

    #on fait pareil en remplaceant formation par classe (cette étape n'est pas forcement necessaire ici puisque chaque formation correspond à une classe)
    liste_surfaces_par_classes=données.groupby("classe")["surfaces"].sum()
    tableau_classes=liste_surfaces_par_classes.reset_index()
    tableau_classes["pourcentage"]=(tableau_classes["surfaces"]/surface_tot)*100 

    #on fusionne les deux tableaux qu'on vient de créer en un seul 
    correspondance = données[["classe", "formation"]].drop_duplicates()
    gro_tableau_avec_toutes_les_info_sur_les_surfaces = pd.merge(tableau_formations, correspondance, on="formation", how="left")

    #on le trie dans l'ordre des pourcentages décroissants pour une meilleure lisibiliser
    res = (gro_tableau_avec_toutes_les_info_sur_les_surfaces.sort_values(by="pourcentage", ascending=False).reset_index(drop=True))

    print(res)
    return res

calculer_surfaces('/home/mlecoz/Téléchargements/geologie_avec_lithologie_haute_soule(2).zip')
        
## 4- Fabriquer une carte colorée des roches.

def carte_lithologique( geologie_avec_lithologie, chemin_sortie) :
    
    """ Crée une carte représentant les différentes classes de roches présentes dans le bassin versant.

    Paramètres
    ----------
    geologie_avec_lithologie : str
        Chemin vers la couche géologique d'entrée
    chemin_sortie : str
        Chemin complet incluant le nom et l'extension (ex: '/chemin/vers/carte.png')
	
    Returns
    -------
    None
        Enregistre une image PNG de la carte lithologique en 2D.
    """

    donnees = gpd.read_file(geologie_avec_lithologie)

    # on choisit quelle colonne utiliser pour colorer et nommer les roches dans la légende
  
    col_legende = "classe_nom" 

    # on cree une figure et un axe 
    # figsize=(10, 8) définit la largeur et la hauteur en pouces ; dpi=300 donne une bonne netteté.
    fig, ax = plt.subplots(figsize=(10, 8), dpi=300)

    # 3. On dessine la carte géographique sur l'axe `ax`.
    donnees.plot(
        column=col_legende,      # colonne qui détermine la couleur de chaque zone de roche
        ax=ax,                   # on dessine dans l'axe créé juste au-dessus
        legend=True,             # affiche la légende avec les noms des catégories
        categorical=True,        # traite la colonne comme des catégories distinctes (et non un dégradé continu)
        cmap="tab20",            # palette de couleurs variées 
        edgecolor="black",       # couleur des contours des polygones
        linewidth=0.2,           # epaisseur fine des contours pour ne pas alourdir la carte
        legend_kwds={            # options de mise en forme de la légende
            "title": "Formations",
            "bbox_to_anchor": (1.02, 1),  # place la legende à droite de la carte en haut
            "loc": "upper left",
            "frameon": True,
        },
    )

    # on ajoute un titre et les noms des axes X et Y.
    ax.set_title("Carte lithologique du bassin versant Haute Soule", fontsize=14, fontweight="bold", pad=12) #on change le titre pour chaque bassin pour que le nom soit affiché sur la carte
    ax.set_xlabel("Coordonnée X")
    ax.set_ylabel("Coordonnée Y")
    ax.set_aspect("equal")       # garde les bonnes proportions géographiques 

    # on ajuste les marges et on enregistre l'image dans l'emplacement choisi
    plt.tight_layout()
    plt.savefig(chemin_sortie, dpi=300, bbox_inches="tight")

    # on ferme la figure en mémoire pour libérer de la RAM (très utile si on trace plusieurs cartes).
    plt.close(fig)
    return

carte_lithologique('/home/mlecoz/Téléchargements/geologie_avec_lithologie_haute_soule(2).zip','/home/mlecoz/Téléchargements/') #on appelle la fonction avec le bon fichier le chemin change en fonction de l'emplacement où est enregistré le fichier, ici le chemin est adapté à un ordinateur personnel sous Linus mint
