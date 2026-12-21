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

## Variante : face avant en bois découpé au laser
- `face_avant_couche1_bois4mm.svg/.dxf` et `face_avant_couche2_bois3mm.svg/.dxf` (mm, 1:1, un fichier par épaisseur, DXF R12 lignes/arcs seulement) : **couche 1** ( bois 4 mm, face visible, logement de la vitre traversant) et **couche 2** ( bois 3 mm, collée derrière, centrée ; elle s'emboîte dans le corps).
- La vitre se pose par l'avant dans la couche 1 (retrait de 0,2 mm) et repose sur la couche 2 ; le circuit passe dans la couche 2.
- Les barrettes `cadre_ecran.stl` se vissent dans les 4 avant-trous de la couche 2 (vis à bois Ø2,2 × 6).
- Utiliser le corps `corps_pour_face_bois.stl` : ses 2 trous du dessous tombent au milieu du chant de la couche 2 (vis à bois Ø2,2 × 8).

## Électronique (v3)
- Plaque à trous 70 × 50 mm (trous de fixation à entraxe 66 × 46), tournée en paysage, USB de l'ESP vers la gauche : 4 plots de 4 mm dans le fond, avant-trou Ø2,1 pour vis auto-taraudeuse M2,5 × 8.
- Sonde SHT40 déportée sur 4 fils, collée dans l'angle bas-droit contre les aérations (loin de la chaleur de l'ESP).
- Passage de câble Ø10 en bas à gauche, à côté de la plaque.
