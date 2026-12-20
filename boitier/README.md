# Boîtier mural v2 (paysage 90 × 60 × 40 mm, face avant bois clair)

Pour l'écran Waveshare 1.69" Touch LCD Module (à gauche) et la plaque à pastilles (sonde SHT40 en bas à droite).

![Aperçu](apercu_boitier_v2.png)

## Pièces
| Fichier | Pièce | Conseil |
|---|---|---|
| `corps.stl` | Fond + 4 côtés, coins arrondis R6 | Fond sur le plateau, sans supports |
| `face_avant.stl` | Face avant 93 × 63 × 5 mm, déborde de 1,5 mm, coins vifs R2,5 | Face visible sur le plateau ; PLA chargé bois ou bois découpé laser |
| `cadre_ecran.stl` | 2 barrettes de maintien de l'écran | À plat |

`boitier_clim_v2.step` : assemblage. `boitier2.py` : modèle paramétrique (CadQuery).

## Écran inséré par l'avant
La vitre (3,82 mm) se loge par l'extérieur dans la face avant et affleure ; elle repose sur un épaulement d'environ 1 mm, le circuit passe au travers. Derrière, 2 barrettes vissées sur le module (4 × M2 × 4) et sur 4 plots de la face avant (4 × M2 × 6 autotaraudeuses) tirent l'écran contre l'épaulement.

## Aérations
- Face inférieure, côté droit (6 fentes, sous la sonde).
- Face droite, au milieu (5 fentes).

## Fixation
- Corps vissé au mur : 2 vis Ø4 tête fraisée (entraxe 60 mm), passage de câble Ø20 au centre.
- Face avant emboîtée (lèvre) et bloquée par 2 vis M3 × 8 par le dessous.
