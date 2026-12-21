# Génère un fichier par couche (DXF R12 LINE/ARC/CIRCLE + SVG mm) pour Sculpteo
import ezdxf, math
def rrect(cx,cy,w,h,r):
    x0,x1,y0,y1=cx-w/2,cx+w/2,cy-h/2,cy+h/2
    return [('L',(x0+r,y0),(x1-r,y0)),('A',(x1-r,y0+r),r,270,360),
            ('L',(x1,y0+r),(x1,y1-r)),('A',(x1-r,y1-r),r,0,90),
            ('L',(x1-r,y1),(x0+r,y1)),('A',(x0+r,y1-r),r,90,180),
            ('L',(x0,y1-r),(x0,y0+r)),('A',(x0+r,y0+r),r,180,270)]
DX=-17.435
parts={
 'face_avant_couche1_bois4mm': ((93,63),[rrect(0,0,93,63,2.5), rrect(DX,0,33.43,41.43,6)]),
 'face_avant_couche2_bois3mm': ((84.4,54.4),[rrect(0,0,84.4,54.4,3.2), rrect(DX,0,31.57,38.98,5)]
     +[[('C',(DX+sx*20,sy*14.965),0.8)] for sx in(-1,1) for sy in(-1,1)]),
}
for name,((W,H),shapes) in parts.items():
    M=0.5; ox,oy=W/2+M,H/2+M; W,H=W+2*M,H+2*M
    d=ezdxf.new('R12'); m=d.modelspace()
    for s in shapes:
        for e in s:
            if e[0]=='L': m.add_line((e[1][0]+ox,e[1][1]+oy),(e[2][0]+ox,e[2][1]+oy))
            elif e[0]=='A': m.add_arc((e[1][0]+ox,e[1][1]+oy),e[2],e[3],e[4])
            else: m.add_circle((e[1][0]+ox,e[1][1]+oy),e[2])
    d.saveas(name+'.dxf')
    P=lambda x,y: f"{x+ox:.3f},{H-(y+oy):.3f}"
    out=[]
    for s in shapes:
        if s[0][0]=='C':
            (cx,cy),r=s[0][1],s[0][2]; out.append(f'<circle cx="{cx+ox:.3f}" cy="{H-(cy+oy):.3f}" r="{r}"/>'); continue
        dd=f"M{P(*s[0][1])}"
        for e in s:
            if e[0]=='L': dd+=f" L{P(*e[2])}"
            else:
                c,r,a2=e[1],e[2],e[4]
                dd+=f" A{r},{r} 0 0 0 {P(c[0]+r*math.cos(math.radians(a2)),c[1]+r*math.sin(math.radians(a2)))}"
        out.append(f'<path d="{dd} Z"/>')
    open(name+'.svg','w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}"><g fill="none" stroke="#000000" stroke-width="0.1">'+''.join(out)+'</g></svg>\n')
    print(name,'ok')
