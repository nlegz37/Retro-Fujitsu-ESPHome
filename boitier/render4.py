import os, sys
os.environ["FACE_BOIS"] = "1"
exec(open("render3.py").read().split("views = [")[0])
# maquette simplifiee de l'electronique
z0 = B.BACK_T + B.PB_STANDOFF
board = cq.Workplane("XY").workplane(offset=z0).center(B.PB_X, B.PB_Y).rect(B.PB_W, B.PB_H).extrude(1.6)
esp = cq.Workplane("XY").workplane(offset=z0 + 1.6 + 8).center(B.PB_X - 35 + 26, 9).rect(53, 28).extrude(4.5)
lin = cq.Workplane("XY").workplane(offset=z0 + 1.6).center(B.PB_X - 35 + 30, -12).rect(42, 20).extrude(11)
sht = cq.Workplane("XY").workplane(offset=B.BACK_T + 6).center(B.W/2 - B.WALL - 12, -B.H/2 + B.WALL + 1.0).rect(18, 2).extrude(20)
M.update({"plaque": tm(board, (0.2, 0.6, 0.3)), "esp": tm(esp, (0.15, 0.15, 0.18)),
          "lin": tm(lin, (0.3, 0.75, 0.4)), "sht": tm(sht, (0.5, 0.25, 0.6))})
views = [
  ("Corps vide : plots, passage câble", shot(["corps"], eye=(-60, 40, 220), target=(0, 0, 10), size=(620, 520), mag=0.85)),
  ("Avec la carte (maquette)", shot(["corps", "plaque", "esp", "lin", "sht"], eye=(-60, 40, 220), target=(0, 0, 10), size=(620, 520), mag=0.85)),
  ("Dessous / côté droit : aérations", shot(["corps"], eye=(160, -110, 110), target=(0, 0, 18), size=(620, 520), mag=0.9)),
]
exec("views_done=1\n" + open("render3.py").read().split("]\n", 1)[0] if False else "")
W = sum(v.width for _, v in views); Hh = views[0][1].height + 40
out = Image.new("RGB", (W, Hh), "white"); d = ImageDraw.Draw(out)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
x = 0
for t, im in views:
    out.paste(im, (x, 40)); d.text((x + 20, 10), t, fill=(40, 40, 40), font=font); x += im.width
out.save("apercu_corps_v3.png"); print("ok")
