# Boitier mural clim -- 60 x 90 x 40 mm (portrait), ecran Waveshare 1.69" Touch
import cadquery as cq

# ---------------- parametres (mm)
W, H, D = 60.0, 90.0, 40.0          # largeur, hauteur, profondeur totale
WALL = 2.5                          # epaisseur des cotes
FRONT = 3.0                         # epaisseur de la face avant
R_V = 6.0                           # rayon des aretes verticales
R_F = 2.0                           # arrondi de l'arete avant
BACK_T = 3.0                        # epaisseur du fond mural
CLR = 0.3                           # jeu d'emboitement du fond

# ecran (en portrait : 33.13 de large, 41.13 de haut, epaisseur 6.66 jusqu'au dos du circuit)
GL_W, GL_H, GL_T, GL_R = 33.13, 41.13, 3.82, 6.0
MOD_T = 6.66
POCKET = 1.5                        # profondeur du logement de la vitre (cote interieur)
WIN_W, WIN_H, WIN_R = GL_W - 2.5, GL_H - 2.5, 4.5   # fenetre visible (recouvre 1,25 mm du bord noir)
HOLE_DX, HOLE_DY = (GL_W - 2 * 5.6) / 2, (GL_H - 2 * 5.6) / 2   # trous du module : 5,6 mm des bords
DISP_TOP = 10.0                     # marge entre le haut du boitier et la vitre
DISP_Y = H / 2 - DISP_TOP - GL_H / 2   # centre de l'ecran (origine = centre de la face)

BOSS_X = 22.0                       # entraxe horizontal des plots du cadre de maintien
BOSS_D = 6.0
PCB_BACK_Z = FRONT - POCKET + MOD_T    # z du dos du module (depuis la face avant)

SENSOR_H = 18.0                     # hauteur du compartiment sonde (en bas)

# ---------------- coque avant
def rrect(w, h, r):
    return cq.Workplane("XY").rect(w, h).extrude(1).edges("|Z").fillet(r).faces("<Z").wires().toPending()

outer = (cq.Workplane("XY").rect(W, H).extrude(D)
         .edges("|Z").fillet(R_V).faces("<Z").edges().fillet(R_F))
inner = (cq.Workplane("XY").workplane(offset=FRONT).rect(W - 2 * WALL, H - 2 * WALL)
         .extrude(D).edges("|Z").fillet(R_V - WALL))
shell = outer.cut(inner)

# fenetre visible + logement de la vitre
win = (cq.Workplane("XY").center(0, DISP_Y).rect(WIN_W, WIN_H).extrude(FRONT)
       .edges("|Z").fillet(WIN_R))
pocket = (cq.Workplane("XY").workplane(offset=FRONT - POCKET).center(0, DISP_Y)
          .rect(GL_W + 0.4, GL_H + 0.4).extrude(POCKET + 0.01).edges("|Z").fillet(GL_R))
shell = shell.cut(win).cut(pocket)

# plots du cadre de maintien (4), avec avant-trou M2
boss_h = PCB_BACK_Z - FRONT
for sx in (-1, 1):
    for sy in (-1, 1):
        p = (cq.Workplane("XY").workplane(offset=FRONT)
             .center(sx * BOSS_X, DISP_Y + sy * HOLE_DY).circle(BOSS_D / 2).extrude(boss_h)
             .faces(">Z").workplane().hole(1.7, boss_h + 1.0))
        shell = shell.union(p)

# cloison du compartiment sonde (laisse un passage de 6 mm a l'arriere pour les fils)
y_part = -H / 2 + SENSOR_H
part = (cq.Workplane("XY").workplane(offset=FRONT)
        .center(0, y_part).rect(W - 2 * WALL, 1.6).extrude(D - FRONT - BACK_T - 6))
shell = shell.union(part)

# aerations : fentes sous le boitier (compartiment sonde) et sur le dessus
def slots_on(face_sel, y_sign):
    s = cq.Workplane("XY")
    res = None
    for i in range(5):
        x = -16 + i * 8
        cut = (cq.Workplane("XZ").workplane(offset=-y_sign * H / 2 - y_sign * 1)
               .center(x, (D - BACK_T) / 2 + 2).slot2D(16, 2.2, 90).extrude(-y_sign * (WALL + 2), both=False))
        res = cut if res is None else res.union(cut)
    return res
bot = None
for i in range(5):
    x = -16 + i * 8
    c = (cq.Workplane("XY").box(2.2, WALL + 2, 14).translate((x, -H / 2 + WALL / 2, FRONT + 4 + 7)))
    bot = c if bot is None else bot.union(c)
top = None
for i in range(5):
    x = -16 + i * 8
    c = (cq.Workplane("XY").box(2.2, WALL + 2, 14).translate((x, H / 2 - WALL / 2, FRONT + 6 + 7)))
    top = c if top is None else top.union(c)
shell = shell.cut(bot).cut(top)

# vis de fermeture : 2 trous M3 sous le boitier, vers les pattes du fond
SCREW_Z = D - BACK_T - 5
for sx in (-1, 1):
    h = cq.Workplane("XZ").workplane(offset=H / 2 + 1).center(sx * 20, SCREW_Z).circle(1.7).extrude(-(WALL + 2))
    shell = shell.cut(h)

# ---------------- fond mural (s'emboite dans l'arriere de la coque)
bw, bh = W - 2 * WALL - 2 * CLR, H - 2 * WALL - 2 * CLR
back = (cq.Workplane("XY").rect(bw, bh).extrude(BACK_T).edges("|Z").fillet(R_V - WALL - CLR))
back = back.faces(">Z").workplane().hole(20)                       # passage du cable de la telecommande
for sy in (-1, 1):                                                 # 2 vis murales, tete fraisee
    back = (back.faces(">Z").workplane(centerOption="CenterOfBoundBox")
            .center(0, sy * 30).cskHole(4.2, 8.5, 90))
# pattes de fixation (vis M3 depuis le dessous de la coque)
for sx in (-1, 1):
    tab = (cq.Workplane("XY").box(8, 8, 8).translate((sx * 20, -bh / 2 + 4, -4)))
    tab = tab.cut(cq.Workplane("XZ").workplane(offset=bh / 2 + 1).center(sx * 20, SCREW_Z - (D - BACK_T))
                  .circle(1.25).extrude(-12))  # avant-trou M3
    back = back.union(tab)
# position finale : fond affleurant a l'arriere de la coque
back = back.translate((0, 0, D - BACK_T))

# ---------------- cadre de maintien de l'ecran (2 barrettes)
FR_T = 2.0
frame = None
for sy in (-1, 1):
    bar = (cq.Workplane("XY").center(0, DISP_Y + sy * HOLE_DY).rect(2 * BOSS_X + 7, 6.5).extrude(FR_T)
           .edges("|Z").fillet(2.5))
    for x in (-BOSS_X, -HOLE_DX, HOLE_DX, BOSS_X):
        bar = bar.cut(cq.Workplane("XY").center(x, DISP_Y + sy * HOLE_DY).circle(1.15).extrude(FR_T))
    frame = bar if frame is None else frame.union(bar)
frame = frame.translate((0, 0, PCB_BACK_Z))

if __name__ == "__main__":
    import cadquery as cq2
    cq2.exporters.export(shell, "coque_avant.stl", tolerance=0.02, angularTolerance=0.1)
    cq2.exporters.export(back, "fond_mural.stl", tolerance=0.02, angularTolerance=0.1)
    cq2.exporters.export(frame, "cadre_ecran.stl", tolerance=0.02, angularTolerance=0.1)
    asm = cq2.Assembly().add(shell, name="coque").add(back, name="fond").add(frame, name="cadre")
    asm.save("boitier_clim.step")
    print("ok", PCB_BACK_Z, boss_h, DISP_Y)
