import cadquery as cq, cairosvg, io
from PIL import Image, ImageDraw, ImageFont
import enjoliveur_ecran as E
def view(shape, d, w=420, h=420):
    svg = cq.occ_impl.exporters.svg.getSVG(shape, opts={"width": w, "height": h, "marginLeft": 20, "marginTop": 20,
          "projectionDir": d, "showAxes": False, "showHidden": False, "strokeWidth": 0.3, "strokeColor": (40, 40, 40)})
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), background_color="white"))).convert("RGB")
leg = E.leg
views = [("Origine Legrand (obturateur)", view(leg, (1, -1.3, 0.9))),
         ("Nouvel enjoliveur : face", view(E.sol, (0, 0, 1))),
         ("Nouvel enjoliveur : 3D arrière", view(E.sol, (1, -1.3, -0.9))),
         ("Profil", view(E.sol, (0, -1, 0)))]
W = sum(v.width for _, v in views) + 30 * len(views); H = max(v.height for _, v in views) + 50
out = Image.new("RGB", (W, H), "white"); dr = ImageDraw.Draw(out)
f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 19)
x = 15
for t, im in views:
    out.paste(im, (x, 45)); dr.text((x + 10, 10), t, fill=(40, 40, 40), font=f); x += im.width + 30
out.save("apercu_enjoliveur_celiane.png"); print("ok")
