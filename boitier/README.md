# Boîtier mural (60 × 90 × 40 mm, portrait)

Pour l'écran Waveshare 1.69" Touch LCD Module monté devant l'ESP32 DevKit.

![Aperçu](apercu_boitier.png)

## Pièces à imprimer
| Fichier | Pièce | Conseil d'impression |
|---|---|---|
| `coque_avant.stl` | Coque (face avant + côtés) | Face avant sur le plateau, sans supports |
| `fond_mural.stl` | Fond vissé au mur | À plat, pattes vers le haut |
| `cadre_ecran.stl` | 2 barrettes de maintien de l'écran | À plat |

`boitier_clim.step` : assemblage complet, pour un service d'impression ou une retouche dans un logiciel de CAO.
`boitier.py` : modèle paramétrique (CadQuery) — dimensions modifiables en tête de fichier.

## Principe
- **Écran** : la vitre se loge par l'intérieur dans une feuillure de 1,5 mm ; la face avant laisse une fenêtre de 30,6 × 38,6 mm (recouvre 1,25 mm du bord noir). Les 2 barrettes se vissent sur les plots du module (4 vis M2 × 4) puis sur les 4 plots de la coque (4 vis M2 × 6 autotaraudeuses, avant-trou 1,7 mm) et plaquent l'écran contre la face avant.
- **Sonde** : compartiment séparé en bas (18 mm), fentes d'aération sous le boîtier ; fentes sur le dessus pour la circulation de l'air.
- **Fixation** : le fond se visse au mur (2 vis à tête fraisée Ø4, entraxe 60 mm), passage de câble Ø20 au centre (trou de l'ancienne télécommande). La coque s'emboîte dessus et se bloque par 2 vis M3 × 8 par le dessous.

## Visserie
- 4 × M2 × 4 (barrettes → module écran)
- 4 × M2 × 6 autotaraudeuses (barrettes → coque)
- 2 × M3 × 8 (coque → fond)
- 2 × vis Ø4 tête fraisée + chevilles (fond → mur)
