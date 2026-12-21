# Enjoliveur Celiane porte-ecran : reprend les pattes de clipsage et la jupe de l'obturateur Legrand 0 681 43
# (repere du fichier Legrand : face avant vers +z, sommet a z = 9,22)
import cadquery as cq, math
leg = cq.importers.importStep("obt.stp").val()

R_CAP = 52.58 / 2
Z_FRONT = 9.0                  # face avant plane (le bombe d'origine culmine a 9,22)
GL_W, GL_H, GL_T, GL_R = 33.13, 41.13, 3.82, 6.0
MOD_T = 6.66
PCB_W, PCB_H, PCB_R = 31.07, 38.48, 5.0
HOLE_DY = (GL_H - 2 * 5.6) / 2
CLR = 0.3
Z_GLASS = Z_FRONT - GL_T - 0.15                 # appui de la vitre (vitre en retrait de 0,15)
Z_PCB = Z_FRONT - 0.15 - MOD_T                  # dos du circuit

def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))

# 1) pattes de clipsage d'origine (+ leur raccord) et jupe peripherique
pattes = None
for sx in (-1, 1):
    b = box(18.3, 21.0, -6.6, 6.6, -13.5, Z_GLASS + 0.01) if sx > 0 else box(-21.0, -18.3, -6.6, 6.6, -13.5, Z_GLASS + 0.01)
    p = leg.intersect(b)
    pattes = p if pattes is None else pattes.fuse(p)
coins = None
for sx in (-1, 1):
    for sy in (-1, 1):
        x0, x1 = sorted((sx * 12.0, sx * 23.5)); y0, y1 = sorted((sy * 12.0, sy * 23.5))
        c = leg.intersect(box(x0, x1, y0, y1, -13.5, Z_GLASS - 1.0))
        coins = c if coins is None else coins.fuse(c)
anneau = cq.Solid.makeCylinder(R_CAP + 1, 5.0, cq.Vector(0, 0, 2.0)).cut(cq.Solid.makeCylinder(24.0, 5.0, cq.Vector(0, 0, 2.0)))
jupe = leg.intersect(anneau)

# 2) chapeau plan : de l'appui de la vitre jusqu'a la face avant
cap = cq.Workplane("XY").workplane(offset=Z_GLASS - 1.6).circle(R_CAP).extrude(Z_FRONT - Z_GLASS + 1.6)
cap = cap.edges(">Z").fillet(0.8)
piece = cap.union(cq.Workplane().add(pattes)).union(cq.Workplane().add(jupe)).union(cq.Workplane().add(coins))
# logement de la vitre + passage du circuit
piece = piece.cut(cq.Workplane("XY").workplane(offset=Z_GLASS).rect(GL_W + CLR, GL_H + CLR).extrude(10).edges("|Z").fillet(GL_R))
piece = piece.cut(cq.Workplane("XY").workplane(offset=Z_PCB - 0.3).rect(PCB_W + 0.5, PCB_H + 0.5).extrude(20).edges("|Z").fillet(PCB_R))
# fentes d'aeration dans les deux croissants lateraux (droite : sonde)
for sx in (-1, 1):
    for i, y in enumerate((-7.5, -2.5, 2.5, 7.5)):
        piece = piece.cut(cq.Workplane("XY").workplane(offset=Z_GLASS - 1.7).center(sx * 22.7, y)
                          .slot2D(4.6, 1.6, 0).extrude(10))
# ne garder que la piece principale (supprime les fragments isoles d'origine)
_sols = sorted(piece.solids().vals(), key=lambda so: so.Volume(), reverse=True)
print("fragments ecartes (mm3) :", [round(so.Volume(), 2) for so in _sols[1:]])
piece = cq.Workplane().add(_sols[0])
sol = piece.val()

if __name__ == "__main__":
    print("valide", sol.isValid(), "solides", len(piece.solids().vals()))
    bb = sol.BoundingBox(); print("bbox", [round(v, 2) for v in (bb.xlen, bb.ylen, bb.zmin, bb.zmax)])
    print("appui vitre z", round(Z_GLASS, 2), "dos circuit z", round(Z_PCB, 2))
    cq.exporters.export(piece, "enjoliveur_ecran_celiane.stl", tolerance=0.02, angularTolerance=0.1)
    cq.exporters.export(piece, "enjoliveur_ecran_celiane.step")
