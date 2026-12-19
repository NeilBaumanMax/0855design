from pathlib import Path
from math import sin,cos
s=Path('tmp/submit_view.py').read_text()
exec(s[:s.index('c = canvas.Canvas')])
plan=s[s.index('wall=HexColor'):s.index('# Main drawing labels')]
exec(plan[plan.index('gears ='):plan.index('for x, z, da')])
front=s[s.index('# Tangent roof'):s.index('txt(c,625,192')]+s[s.index("dim(80,240,488"):s.index("dim(30,570,516")]
front=front.replace('x,66,x,499','x,94,x,499')
folder=Path(OUT).parent
def frame(w,h):
    c.setLineWidth(.12*mm)
    for i in range(10,w,5):
        c.setStrokeColor(HexColor('#d6e2e9' if i%10==0 else '#edf1f4'))
        c.line(i*mm,10*mm,i*mm,(h-10)*mm)
    for i in range(10,h,5):
        c.setStrokeColor(HexColor('#d6e2e9' if i%10==0 else '#edf1f4'))
        c.line(10*mm,i*mm,(w-10)*mm,i*mm)
    c.setStrokeColor(black)
    c.setLineWidth(.24*mm)
    c.rect(6*mm,6*mm,(w-12)*mm,(h-12)*mm)
def rule(x,y):
    c.setLineWidth(.35*mm)
    c.line(x*mm,y*mm,(x+100)*mm,y*mm)
    for i in range(0,101,10): c.line((x+i)*mm,y*mm,(x+i)*mm,(y+2)*mm)
    txt(c,x,y+4,'纸面校验长度  100 mm',3.2)
def draw(src,x,y,k):
    c.saveState()
    c.translate(x*mm,y*mm)
    c.scale(k,k)
    exec(src,globals())
    c.restoreState()
p=folder/'装配草图_500×350_单张双视图_1比2.pdf'
c=canvas.Canvas(str(p),pagesize=(350*mm,500*mm))
c.setTitle('减速器装配草图  |  350 × 500 mm  |  1:2')
frame(350,500)
draw(front,15,260,.5)
draw(plan,15,-5,.5)
txt(c,12,483,'主视图',4.5,ink)
txt(c,12,474,'比例  1:2',3.6)
txt(c,12,466,'单位  mm',3.5)
txt(c,12,274,'俯视图',4.5,ink)
txt(c,98,273,'两级斜齿圆柱齿轮减速器      /      轴承   6207、6307、6212      /      支承跨距  240',3.6)
txt(c,42,61,'箱体主体   540 × 230       含座长   280       含端盖长   300',3.7)
txt(c,42,52,'输入端与输出端各一只透盖，其余四只为闷盖。',3.5)
rule(42,29)
c.save()
p2=folder/'装配草图_500×350_俯视图拼接_1比1.pdf'
c=canvas.Canvas(str(p2),pagesize=(500*mm,350*mm))
c.setTitle('减速器俯视图  |  500 × 350 mm  |  1:1')
for i,loc in enumerate(['左上','右上','左下','右下']):
    frame(500,350)
    dx=80-300*(i%2)
    dy=-265+280*(i//2)
    c.saveState()
    path=c.beginPath()
    path.rect(10*mm,12*mm,480*mm,305*mm)
    c.clipPath(path,stroke=0)
    draw(plan,dx,dy,1)
    c.restoreState()
    txt(c,12,331,f'俯视图    1:1     /     {i+1}   {loc}      ·      500 × 350 mm 横放',5,ink)
    txt(c,164,331,'按十字对齐拼接，横向相邻纸张重叠 200 mm，纵向重叠 70 mm。',4)
    rule(380,326)
    for a in (405,425):
        for b in (19,32):
            x=a-300*(i%2)
            y=b+280*(i//2)
            c.setStrokeColor(HexColor('#b64f24'))
            c.setLineWidth(.3*mm)
            c.line((x-4)*mm,y*mm,(x+4)*mm,y*mm)
            c.line(x*mm,(y-4)*mm,x*mm,(y+4)*mm)
            c.circle(x*mm,y*mm,2*mm)
    c.showPage()
c.save()
import pymupdf as f
for p in [p,p2]:
    doc=f.open(p)
    for j,page in enumerate(doc):
        page.get_pixmap(matrix=f.Matrix(.67,.67) if len(doc)==1 else f.Matrix(.29,.29)).save(f'/tmp/p500{len(doc)}{j}.png')
