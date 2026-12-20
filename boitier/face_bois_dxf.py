# Face avant en bois decoupee au laser : 2 couches collees (DXF en mm)
import math, ezdxf
from ezdxf import units
import boitier2 as B

L1_T, L2_T = 4.0, 3.0                  # epaisseurs : couche visible 4 mm (vitre), couche arriere 3 mm
FW, FH, FR = B.W + 2 * B.OVER, B.H + 2 * B.OVER, B.R_F            # 93 x 63, R2,5
LIP_W = B.W - 2 * B.WALL - 2 * B.CLR                               # 84,4
LIP_H = B.H - 2 * B.WALL - 2 * B.CLR                               # 54,4
LIP_R = B.R_V - B.WALL - B.CLR
GW, GH = B.GL_W + 0.3, B.GL_H + 0.3                                # logement vitre
PW, PH = B.PCB_W + 0.5, B.PCB_H + 0.5                              # passage du circuit
DX, DY = B.DISP_X, B.DISP_Y

def rrect(msp, cx, cy, w, h, r, layer):
    r = min(r, w / 2, h / 2)
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    b = math.tan(math.radians(90) / 4)   # bulge d'un quart de cercle
    pts = [(x0 + r, y0, 0), (x1 - r, y0, b), (x1, y0 + r, 0), (x1, y1 - r, b),
           (x1 - r, y1, 0), (x0 + r, y1, b), (x0, y1 - r, 0), (x0, y0 + r, b)]
    msp.add_lwpolyline([(p[0], p[1], 0, 0, p[2]) for p in pts], format="xyseb", close=True,
                       dxfattribs={"layer": layer})

doc = ezdxf.new("R2010", setup=True)
doc.units = units.MM
doc.layers.add("COUCHE1_4mm", color=1)
doc.layers.add("COUCHE2_3mm", color=5)
doc.layers.add("INFO_NE_PAS_DECOUPER", color=8)
msp = doc.modelspace()

# Couche 1 (visible, 4 mm) : contour 93 x 63 + logement de la vitre (traversant)
rrect(msp, 0, 0, FW, FH, FR, "COUCHE1_4mm")
rrect(msp, DX, DY, GW, GH, B.GL_R, "COUCHE1_4mm")

# Couche 2 (arriere, 3 mm) : s'emboite dans le corps ; passage du circuit, avant-trous des barrettes
OFF = FW + 15
rrect(msp, OFF, 0, LIP_W, LIP_H, LIP_R, "COUCHE2_3mm")
rrect(msp, OFF + DX, DY, PW, PH, B.PCB_R, "COUCHE2_3mm")
for sx in (-1, 1):
    for sy in (-1, 1):
        msp.add_circle((OFF + DX + sx * B.BOSS_DX, DY + sy * B.HOLE_DY), 0.8, dxfattribs={"layer": "COUCHE2_3mm"})

# reperes (a ne pas decouper)
t = {"layer": "INFO_NE_PAS_DECOUPER", "height": 3.0}
msp.add_text("COUCHE 1 - bois 4 mm - face visible", dxfattribs=t).set_placement((-FW / 2, FH / 2 + 4))
msp.add_text("COUCHE 2 - bois 3 mm - collee derriere, centree", dxfattribs=t).set_placement((OFF - LIP_W / 2, FH / 2 + 4))
msp.add_text("Unites : mm - echelle 1:1", dxfattribs=t).set_placement((-FW / 2, -FH / 2 - 8))
doc.saveas("face_avant_bois.dxf")

# apercu SVG/PNG
import matplotlib; matplotlib.use("Agg")
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
import matplotlib.pyplot as plt
fig = plt.figure(figsize=(12, 5), dpi=130); ax = fig.add_axes([0, 0, 1, 1])
ctx = RenderContext(doc); Frontend(ctx, MatplotlibBackend(ax)).draw_layout(msp)
ax.set_facecolor("white"); fig.patch.set_facecolor("white")
fig.savefig("face_avant_bois_apercu.png", facecolor="white")
print("ok", LIP_W, LIP_H, round(LIP_R, 2), "vitre", GW, GH, "pcb", PW, PH, "pcb_back_depth", 6.66 + (L1_T - B.GL_T))
