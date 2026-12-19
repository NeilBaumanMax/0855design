from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from pathlib import Path
from math import *
import json,pymupdf
out,diagrams,life,fat=json.load(open('tmp/beam.json'))
base=next(Path('mine').glob('03*'))
name=base/'三轴受力弯矩扭矩图.pdf'
pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
c=canvas.Canvas(str(name),pagesize=A4)
c.setTitle('第二次提交 · 三轴受力与弯矩图')
ink='#143759'
def line(x,y,a,b,col=ink,lw=1):
 c.setStrokeColor(col);c.setLineWidth(lw);c.line(x,y,a,b)
def txt(x,y,t,size=10,col=ink):
 c.setFont('STSong-Light',size);c.setFillColor(col);c.drawCentredString(x,y,str(t))
def X(u):return 95+1.65*u
for i,(loads,A,B,T) in enumerate(diagrams):
 txt(296,801,['输入轴 I','中间轴 II','输出轴 III'][i]+'    /    载荷与内力',17)
 txt(296,779,'力用 N，长度用 mm，力矩用 N·m。两平面按名义载荷绘制。',10)
 us=[0]+[g[0] for g in loads]+[240]
 for u in us:
  line(X(u),90,X(u),743,'#cadae1',.6)
  txt(X(u),752,('A' if u==0 else 'B' if u==240 else '齿轮 '+str([[1],[2,3],[4]][i][us.index(u)-1]))+'   '+str(u),10)
 for j,y in enumerate([689,590]):
  txt(43,y-4,['切向力','径向力'][j])
  line(95,y,491,y)
  for u,v in zip(us,[A[j]]+[g[j+1] for g in loads]+[B[j]]):
   x=X(u);h=1 if v>0 else -1
   for dx in [-3,3]:line(x,y+26*h,x+dx,y+19*h,'#ad492e')
   line(x,y,x,y+h*26,'#ad492e',1.5)
   txt(x,y+38*h-3,f'{v:+.2f}')
 txt(298,530,'轴向力偶 q（N·m）   '+'     '.join(f'u={u}  {q/1000:+.3f}' for u,t,r,q in loads))
 pts=[]
 for u in us:
  for side in ([0,1] if u not in [0,240] else [0]):
   mt,mr=[a*u for a in A]
   for h,t,r,q in loads:
    if h<u or (h==u and side):mt+=t*(u-h);mr+=r*(u-h)+q
   pts.append((u,mt/1000,mr/1000,hypot(mt,mr)/1000,side))
 for j,y in enumerate([455,349,238]):
  txt(45,y-3,['切向弯矩','径向弯矩','合成弯矩'][j])
  line(95,y,491,y,'#8293a0',.7)
  scale=36/max(abs(p[j+1]) for p in pts)
  for a,b in zip(pts,pts[1:]):
   for k in range(30):
    def point(t):
     v=[p+(q-p)*t for p,q in zip(a,b)]
     return X(v[0]),y+scale*(hypot(*v[1:3]) if j==2 else v[j+1])
    line(*point(k/30),*point((k+1)/30),'#006d70',1.55)
  for u,mt,mr,m,side in pts:
   v=[mt,mr,m][j]
   if j==0 and side:continue
   dx=(24 if side else -24) if j and u not in [0,240] else 0
   txt(X(u)+dx,y+v*scale+(6 if v>=0 else -13),f'{v:.2f}' if abs(v)>.001 else '0',9)
 txt(45,119,'扭矩')
 a,b=[(60,X(55)),(X(55),X(160)),(X(160),534)][i]
 line(60,122,534,122,'#8293a0')
 line(a,122,a,155);line(a,155,b,155);line(b,155,b,122)
 txt((a+b)/2,162,f'{T:.2f}')
 txt(296,69,'轴向力（A 指向 B 为正）    '+['齿轮 1  −370.1     B  +370.1','齿轮 2  +370.1     齿轮 3  −1302.7     A  +932.6','齿轮 4  +1302.7     A  −1302.7'][i])
 txt(296,45,'扭矩取绝对值。轴伸段示意，支点间按比例。弯扭校核时另乘使用系数 1.25。',9)
 c.showPage()
c.save()
d=pymupdf.open(name)
for i,page in enumerate(d):
 page.get_pixmap(matrix=pymupdf.Matrix(1.45,1.45)).save(base/f'轴系内力图{i+1}.png')
 page.get_pixmap(matrix=pymupdf.Matrix(.65,.65)).save(f'tmp/plot{i}.png')
