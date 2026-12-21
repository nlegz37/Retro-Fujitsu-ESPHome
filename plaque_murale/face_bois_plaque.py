import ezdxf, math
from plaque_murale import S, R_S, GL_W, GL_H, GL_R, DY, SLOTS, SLOT_L, SLOT_W, CLR
def rrect(cx,cy,w,h,r):
    x0,x1,y0,y1=cx-w/2,cx+w/2,cy-h/2,cy+h/2
    return [('L',(x0+r,y0),(x1-r,y0)),('A',(x1-r,y0+r),r,270,360),('L',(x1,y0+r),(x1,y1-r)),('A',(x1-r,y1-r),r,0,90),
            ('L',(x1-r,y1),(x0+r,y1)),('A',(x0+r,y1-r),r,90,180),('L',(x0,y1-r),(x0,y0+r)),('A',(x0+r,y0+r),r,180,270)]
def slot(cx,cy,l,w):
    r=w/2; a=l/2-r
    return [('L',(cx-a,cy-r),(cx+a,cy-r)),('A',(cx+a,cy),r,270,450),('L',(cx+a,cy+r),(cx-a,cy+r)),('A',(cx-a,cy),r,90,270)]
shapes=[rrect(0,0,S,S,R_S), rrect(0,DY,GL_W+CLR,GL_H+CLR,GL_R)]+[slot(x,y,SLOT_L,SLOT_W) for x,y in SLOTS]
M=0.5; W=H=S+2*M; ox=oy=S/2+M
name='plaque_face_bois_4mm'
d=ezdxf.new('R12'); m=d.modelspace()
for s in shapes:
    for e in s:
        if e[0]=='L': m.add_line((e[1][0]+ox,e[1][1]+oy),(e[2][0]+ox,e[2][1]+oy))
        else: m.add_arc((e[1][0]+ox,e[1][1]+oy),e[2],e[3],e[4])
d.saveas(name+'.dxf')
P=lambda x,y: f"{x+ox:.3f},{H-(y+oy):.3f}"
out=[]
for s in shapes:
    dd=f"M{P(*s[0][1])}"
    for e in s:
        if e[0]=='L': dd+=f" L{P(*e[2])}"
        else:
            c,r,a2=e[1],e[2],e[4]
            dd+=f" A{r},{r} 0 0 0 {P(c[0]+r*math.cos(math.radians(a2)),c[1]+r*math.sin(math.radians(a2)))}"
    out.append(f'<path d="{dd} Z"/>')
open(name+'.svg','w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}"><g fill="none" stroke="#000000" stroke-width="0.1">'+''.join(out)+'</g></svg>\n')
print('ok', ezdxf.readfile(name+'.dxf').audit().has_errors)
