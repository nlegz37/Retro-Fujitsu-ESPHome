import cadquery as cq, cairosvg, io, re
from PIL import Image, ImageDraw, ImageFont
import plaque_murale as P
def view(shape, d, w=430, h=430):
    svg = cq.occ_impl.exporters.svg.getSVG(shape.val(), opts={"width": w, "height": h, "marginLeft": 20, "marginTop": 20,
          "projectionDir": d, "showAxes": False, "showHidden": False, "strokeWidth": 0.35, "strokeColor": (40, 40, 40)})
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), background_color="white"))).convert("RGB")
k = 4.6; sz = int(P.S * k)
im_mock = Image.new("RGB", (sz + 20, sz + 20), "white"); dm = ImageDraw.Draw(im_mock)
T = lambda x, y: (10 + (x + P.S / 2) * k, 10 + (P.S / 2 - y) * k)
dm.rounded_rectangle([T(-P.S/2, P.S/2), T(P.S/2, -P.S/2)], radius=P.R_S * k, fill=(232, 207, 160), outline=(150, 115, 70), width=2)
gw, gh = (P.GL_W + P.CLR) / 2, (P.GL_H + P.CLR) / 2
dm.rounded_rectangle([T(-gw, P.DY + gh), T(gw, P.DY - gh)], radius=P.GL_R * k, fill=(20, 20, 24))
dm.rounded_rectangle([T(-14, P.DY + 16.3), T(14, P.DY - 16.3)], radius=8, fill=(25, 45, 70))
for x, y in P.SLOTS:
    dm.rounded_rectangle([T(x - P.SLOT_L / 2, y + P.SLOT_W / 2), T(x + P.SLOT_L / 2, y - P.SLOT_W / 2)], radius=P.SLOT_W * k / 2, fill=(70, 55, 40))
views = [("Face bois (montée)", im_mock),
         ("Support : face avant", view(P.sup, (0, 0, 1))),
         ("Support : côté mur (vu de derrière)", view(P.sup, (0, 0, -1))),
         ("Barrettes écran", view(P.bars, (0, 0, -1), 300, 300))]
W = sum(v.width for _, v in views) + 30 * len(views); H = max(v.height for _, v in views) + 50
out = Image.new("RGB", (W, H), "white"); dr = ImageDraw.Draw(out)
f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
x = 15
for t, im in views:
    out.paste(im, (x, 45 + (H - 50 - im.height) // 2)); dr.text((x + 10, 10), t, fill=(40, 40, 40), font=f); x += im.width + 30
out.save("apercu_plaque_murale.png"); print("ok")
