# Plaque murale pour boite d'encastrement standard (vis a entraxe 60 mm)
#  - support imprime 80 x 80 x 6 (visse sur la boite, tient l'ecran et la sonde)
#  - face bois 80 x 80 x 4 decoupee laser (vitre affleurante, fentes d'aeration), tenue par aimants
import cadquery as cq, math

S, R_S = 80.0, 2.5            # cote de la plaque, rayon des coins
T_SUP = 6.0                   # epaisseur du support imprime
T_BOIS = 4.0                  # epaisseur de la face bois

# ecran Waveshare 1.69" en portrait
GL_W, GL_H, GL_T, GL_R = 33.13, 41.13, 3.82, 6.0
MOD_T = 6.66                  # vitre -> dos du circuit
PCB_W, PCB_H, PCB_R = 31.07, 38.48, 5.0
HOLE_DY = (GL_H - 2 * 5.6) / 2
BAR_DX = 20.0                 # vis des barrettes
DY = 5.0                      # centre ecran decale vers le haut (aerations en bas)
CLR = 0.3

# boite d'encastrement : vis a 60 mm, positions horizontales ET verticales (lumieres +-6 deg)
BOX_R = 30.0
# sonde SHT40 (carte 25,4 x 17,8) en bas a droite, composants vers l'avant
SH_W, SH_H, SH_X, SH_Y = 25.4 + 0.6, 17.8 + 0.6, 21.0, -26.0
SH_DEPTH = 4.8                # circuit 1,6 + connecteurs ~2,9 + jeu
MAG_X, MAG_Y, MAG_D, MAG_DEPTH = 35.0, 12.0, 6.3, 4.3   # aimants 6 x 2 sur les bords gauche/droit (un dans le support, un colle sous le bois)

sup = cq.Workplane("XY").rect(S, S).extrude(T_SUP).edges("|Z").fillet(R_S)
# ouverture du circuit de l'ecran (traversante : passage des fils vers la boite)
sup = sup.cut(cq.Workplane("XY").center(0, DY).rect(PCB_W + 0.5, PCB_H + 0.5).extrude(T_SUP).edges("|Z").fillet(PCB_R))
# logement des 2 barrettes cote mur : leur face avant au niveau du dos du circuit
pcb_back = MOD_T + (T_BOIS - GL_T) - T_BOIS          # profondeur du dos du circuit dans le support
bar_pocket = T_SUP - pcb_back
for sy in (-1, 1):
    sup = sup.cut(cq.Workplane("XY").center(0, DY + sy * HOLE_DY).rect(2 * BAR_DX + 7.6, 7.1).extrude(bar_pocket))
    for sx in (-1, 1):
        sup = sup.cut(cq.Workplane("XY").center(sx * BAR_DX, DY + sy * HOLE_DY).circle(0.85).extrude(T_SUP - 0.8))
# lumieres des vis de la boite + lamage des tetes
def arc_slot(r, a0, w, depth, z0=0.0, half=6.0):
    a1, a2 = math.radians(a0 - half), math.radians(a0 + half)
    n = 12
    outer = [(  (r + w/2) * math.cos(a1 + (a2-a1)*k/n), (r + w/2) * math.sin(a1 + (a2-a1)*k/n)) for k in range(n+1)]
    inner = [(  (r - w/2) * math.cos(a2 - (a2-a1)*k/n), (r - w/2) * math.sin(a2 - (a2-a1)*k/n)) for k in range(n+1)]
    wp = cq.Workplane("XY").workplane(offset=z0).polyline(outer + inner).close().extrude(depth)
    for a in (a1, a2):
        wp = wp.union(cq.Workplane("XY").workplane(offset=z0).center(r*math.cos(a), r*math.sin(a)).circle(w/2).extrude(depth))
    return wp
for a in (0, 90, 180, 270):
    sup = sup.cut(arc_slot(BOX_R, a, 4.0, T_SUP))
    sup = sup.cut(arc_slot(BOX_R, a, 7.5, 3.5, T_SUP - 3.5))
# logement de la sonde (ouvert vers l'avant) + trou pour ses 4 fils
sup = sup.cut(cq.Workplane("XY").workplane(offset=T_SUP - SH_DEPTH).center(SH_X, SH_Y)
              .rect(SH_W, SH_H).extrude(SH_DEPTH).edges("|Z").fillet(1.0))
sup = sup.cut(cq.Workplane("XY").center(SH_X - 8, SH_Y + 4).circle(2.5).extrude(T_SUP))
# aimants aux 4 coins
for sx in (-1, 1):
    for sy in (-1, 1):
        sup = sup.cut(cq.Workplane("XY").workplane(offset=T_SUP - MAG_DEPTH).center(sx * MAG_X, sy * MAG_Y)
                      .circle(MAG_D / 2).extrude(MAG_DEPTH))

# barrettes de maintien de l'ecran (2 x)
bars = None
for sy in (-1, 1):
    b = cq.Workplane("XY").center(0, DY + sy * HOLE_DY).rect(2 * BAR_DX + 7, 6.5).extrude(2.0).edges("|Z").fillet(1.5)
    for sx in (-1, 1):
        b = b.cut(cq.Workplane("XY").center(sx * BAR_DX, DY + sy * HOLE_DY).circle(1.15).extrude(2.0))
    bars = b if bars is None else bars.union(b)

# ---------------- face bois (profil 2D)
SLOTS = [(-20.5, y) for y in (-21, -25, -29, -33)] + [(20.5, y) for y in (-21, -25, -29, -33)]
SLOT_L, SLOT_W = 23.0, 2.0
if __name__ == "__main__":
    print("dos circuit dans support", round(pcb_back, 2), "logement barrettes", round(bar_pocket, 2))
    print("valide", sup.val().isValid())
    cq.exporters.export(sup, "support_plaque.stl", tolerance=0.02, angularTolerance=0.1)
    cq.exporters.export(bars, "barrettes_ecran.stl", tolerance=0.02, angularTolerance=0.1)
    cq.exporters.export(sup, "support_plaque.step")
