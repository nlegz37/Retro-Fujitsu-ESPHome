# Boitier mural clim v2 -- paysage 90 x 60, profondeur 40, face avant rapportee debordante
import cadquery as cq

# ---------------- parametres (mm)
W, H = 90.0, 60.0            # corps : largeur x hauteur
D_TOT = 40.0                 # profondeur totale (corps + face avant)
F_T = 5.0                    # epaisseur de la face avant (vitre 3,82 affleurante + epaulement)
D = D_TOT - F_T              # profondeur du corps (fond + 4 cotes)
WALL = 2.5                   # epaisseur des cotes
BACK_T = 3.0                 # epaisseur du fond (cote mur)
R_V = 6.0                    # rayon des coins du corps
OVER = 1.5                   # debord de la face avant tout autour
R_F = 2.5                    # coins de la face avant : plus vifs que le corps
CLR = 0.3                    # jeu d'emboitement

# ecran Waveshare 1.69" (pose en portrait : vitre 33,13 x 41,13)
GL_W, GL_H, GL_T, GL_R = 33.13, 41.13, 3.82, 6.0
MOD_T = 6.66
PCB_W, PCB_H, PCB_R = 31.07, 38.48, 5.0       # circuit du module (en portrait)
HOLE_DX, HOLE_DY = (GL_W - 2 * 5.6) / 2, (GL_H - 2 * 5.6) / 2
DISP_LEFT = 11.0                              # marge entre le bord gauche du corps et la vitre
DISP_X = -W / 2 + DISP_LEFT + GL_W / 2        # centre de l'ecran (a gauche)
DISP_Y = 0.0
BOSS_DX = 20.0
BOSS_D = 6.0

# ---------------- corps : fond + 4 cotes, ouvert vers l'avant (z = D)
body = (cq.Workplane("XY").rect(W, H).extrude(D)
        .edges("|Z").fillet(R_V).faces("<Z").edges().fillet(1.5))
cav = (cq.Workplane("XY").workplane(offset=BACK_T).rect(W - 2 * WALL, H - 2 * WALL)
       .extrude(D).edges("|Z").fillet(R_V - WALL))
body = body.cut(cav)

# fond : 2 vis murales (fraisage cote interieur) + passage de cable central
for sx in (-1, 1):
    body = body.cut(cq.Workplane("XY").center(sx * 30, 0).circle(2.2).extrude(BACK_T))
    body = body.cut(cq.Workplane("XY").workplane(offset=BACK_T - 2.2).center(sx * 30, 0)
                    .circle(2.2).workplane(offset=2.2).circle(4.4).loft())
# passage de cable : en bas a gauche, dans la bande libre a cote de la plaque (cote borniers LIN)
CABLE_X, CABLE_Y, CABLE_D = -36.5, -13.0, 10.0
body = body.cut(cq.Workplane("XY").center(CABLE_X, CABLE_Y).circle(CABLE_D / 2).extrude(BACK_T))

# plaque veroboard 70 x 50 (trous de fixation a entraxe 66 x 46), tournee en paysage,
# USB de l'ESP vers la gauche : 4 plots avec avant-trou pour vis auto-taraudeuse M2,5
PB_W, PB_H, PB_DX, PB_DY = 70.0, 50.0, 66.0, 46.0
PB_X = W / 2 - WALL - 3.0 - PB_W / 2       # bord droit de la plaque a 3 mm de la paroi
PB_Y = 0.0
PB_STANDOFF = 4.0                           # hauteur des plots (degagement des soudures)
for sx in (-1, 1):
    for sy in (-1, 1):
        body = body.union(cq.Workplane("XY").workplane(offset=BACK_T)
                          .center(PB_X + sx * PB_DX / 2, PB_Y + sy * PB_DY / 2)
                          .circle(2.75).extrude(PB_STANDOFF))
        body = body.cut(cq.Workplane("XY").workplane(offset=BACK_T - 1.0)
                        .center(PB_X + sx * PB_DX / 2, PB_Y + sy * PB_DY / 2)
                        .circle(1.05).extrude(PB_STANDOFF + 1.0))

# aerations : face inferieure a droite et bas de la face droite (sonde SHT40 deportee sur fils, collee dans l'angle)
SLOT_W, SLOT_L = 2.2, 20.0
zc = BACK_T + (D - BACK_T) / 2
for i in range(6):
    x = W / 2 - 10 - i * 5.0
    body = body.cut(cq.Workplane("XY").box(SLOT_W, WALL + 2, SLOT_L).edges("|Y").fillet(1.0)
                    .translate((x, -H / 2 + WALL / 2, zc)))
for i in range(4):
    y = -H / 2 + 9 + i * 4.0          # en bas de la face droite, au niveau de la sonde
    body = body.cut(cq.Workplane("XY").box(WALL + 2, SLOT_W, SLOT_L).edges("|X").fillet(1.0)
                    .translate((W / 2 - WALL / 2, y, zc)))

# trous des 2 vis de fermeture (M3 par le dessous, vers les pattes de la face avant)
SCREW_X = (-25.0, 12.0)
import os
WOOD = os.environ.get('FACE_BOIS') == '1'   # face avant bois 2 couches : vis dans le chant de la couche arriere
SCREW_Z = D - 1.5 if WOOD else D - 4.0
for x in SCREW_X:
    hd = 2.6 if WOOD else 3.4
    body = body.cut(cq.Workplane("XY").box(hd, WALL + 2, hd).translate((x, -H / 2 + WALL / 2, SCREW_Z))
                    .edges("|Y").fillet(hd / 2 - 0.05))

# ---------------- face avant (rapportee, deborde de OVER tout autour)
front = (cq.Workplane("XY").rect(W + 2 * OVER, H + 2 * OVER).extrude(F_T)
         .edges("|Z").fillet(R_F).faces(">Z").edges().chamfer(0.6))
# levre d'emboitement (s'engage dans l'ouverture du corps)
lip_o_w, lip_o_h = W - 2 * WALL - 2 * CLR, H - 2 * WALL - 2 * CLR
lip = (cq.Workplane("XY").workplane(offset=-3.0).rect(lip_o_w, lip_o_h).extrude(3.0)
       .edges("|Z").fillet(R_V - WALL - CLR))
lip = lip.cut(cq.Workplane("XY").workplane(offset=-3.0).rect(lip_o_w - 3.0, lip_o_h - 3.0).extrude(3.0)
              .edges("|Z").fillet(max(R_V - WALL - CLR - 1.5, 0.5)))
front = front.union(lip)
# ecran insere PAR L'EXTERIEUR : logement de la vitre (affleurante) + epaulement au format du circuit
front = front.cut(cq.Workplane("XY").workplane(offset=F_T - GL_T).center(DISP_X, DISP_Y)
                  .rect(GL_W + 0.3, GL_H + 0.3).extrude(GL_T + 0.01).edges("|Z").fillet(GL_R))
front = front.cut(cq.Workplane("XY").workplane(offset=-0.01).center(DISP_X, DISP_Y)
                  .rect(PCB_W + 0.5, PCB_H + 0.5).extrude(F_T).edges("|Z").fillet(PCB_R))
# plots du cadre de maintien (diriges vers l'interieur, z negatif)
PCB_BACK = MOD_T - F_T             # recul du dos du module derriere la face interieure
for sx in (-1, 1):
    for sy in (-1, 1):
        p = (cq.Workplane("XY").workplane(offset=-PCB_BACK).center(DISP_X + sx * BOSS_DX, DISP_Y + sy * HOLE_DY)
             .circle(BOSS_D / 2).extrude(PCB_BACK).faces("<Z").workplane().hole(1.7, PCB_BACK + 1.0))
        front = front.union(p)
# pattes de fermeture (vis M3 depuis le dessous du corps)
for x in SCREW_X:
    tab = cq.Workplane("XY").box(8, 7, 8).translate((x, -lip_o_h / 2 + 3.5 + 1.5, -4.0))
    tab = tab.cut(cq.Workplane("XY").box(2.5, 12, 2.5).translate((x, -lip_o_h / 2 + 3.5, -4.0)))
    front = front.union(tab)
front = front.translate((0, 0, D))      # position finale : contre l'ouverture du corps

# ---------------- cadre de maintien de l'ecran (2 barrettes)
FR_T = 2.0
frame = None
for sy in (-1, 1):
    bar = (cq.Workplane("XY").center(DISP_X, DISP_Y + sy * HOLE_DY).rect(2 * BOSS_DX + 7, 6.5).extrude(FR_T)
           .edges("|Z").fillet(2.5))
    for dx in (-BOSS_DX, -HOLE_DX, HOLE_DX, BOSS_DX):
        bar = bar.cut(cq.Workplane("XY").center(DISP_X + dx, DISP_Y + sy * HOLE_DY).circle(1.15).extrude(FR_T))
    frame = bar if frame is None else frame.union(bar)
frame = frame.translate((0, 0, D - PCB_BACK - FR_T))

if __name__ == "__main__":
    cq.exporters.export(body, "corps.stl", tolerance=0.02, angularTolerance=0.1)
    cq.exporters.export(front, "face_avant.stl", tolerance=0.02, angularTolerance=0.1)
    cq.exporters.export(frame, "cadre_ecran.stl", tolerance=0.02, angularTolerance=0.1)
    asm = cq.Assembly().add(body, name="corps").add(front, name="face_avant").add(frame, name="cadre")
    asm.export("boitier_clim_v2.step")
    print("ok", DISP_X, PCB_BACK)
