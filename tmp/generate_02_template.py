from math import pi
from reportlab.lib.colors import Color, HexColor, black, white
from reportlab.lib.pagesizes import A1, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm


OUT = "/Users/neil/Documents/Project/0855design/mine/02_第二阶段_装配草图/02草图_1比1定位模板.pdf"
PAGE = landscape(A1)
W, H = PAGE
FONT = "STSong-Light"
pdfmetrics.registerFont(UnicodeCIDFont(FONT))


def px(x):
    return (x + 20) * mm


def py(z):
    return (560 - z) * mm


def rect_model(c, xmin, xmax, zmin, zmax, stroke=black, sw=0.3, fill=None, dash=None):
    c.saveState()
    c.setStrokeColor(stroke)
    c.setLineWidth(sw * mm)
    if dash:
        c.setDash([v * mm for v in dash], 0)
    if fill is None:
        c.rect(px(xmin), py(zmax), (xmax - xmin) * mm, (zmax - zmin) * mm, stroke=1, fill=0)
    else:
        c.setFillColor(fill)
        c.rect(px(xmin), py(zmax), (xmax - xmin) * mm, (zmax - zmin) * mm, stroke=1, fill=1)
    c.restoreState()


def line_model(c, x1, z1, x2, z2, color=black, sw=0.25, dash=None):
    c.saveState()
    c.setStrokeColor(color)
    c.setLineWidth(sw * mm)
    if dash:
        c.setDash([v * mm for v in dash], 0)
    c.line(px(x1), py(z1), px(x2), py(z2))
    c.restoreState()


def txt(c, x, y, text, size=3.0, color=black):
    c.saveState()
    c.setFillColor(color)
    c.setFont(FONT, size * mm)
    c.drawString(x * mm, y * mm, text)
    c.restoreState()


def right_txt(c, x, y, text, size=3.0, color=black):
    c.saveState()
    c.setFillColor(color)
    c.setFont(FONT, size * mm)
    c.drawRightString(x * mm, y * mm, text)
    c.restoreState()


ink=HexColor("#004879")
def label(x,z,t,vertical=False,size=4.4):
    c.saveState()
    c.translate(px(x),py(z))
    if vertical: c.rotate(90)
    f="Helvetica-Bold"
    w=pdfmetrics.stringWidth(t,f,size*mm)
    c.setFillColor(white)
    c.rect(-w/2-mm,-1.25*mm,w+2*mm,(size+1.7)*mm,fill=1,stroke=0)
    c.setFont(f,size*mm)
    c.setFillColor(ink)
    c.drawCentredString(0,0,t)
    c.restoreState()

def dim(a,b,pos,t,v=False):
    c.saveState()
    c.translate(px(pos if v else a),py(b if v else pos))
    if v: c.rotate(90)
    c.scale(mm,mm)
    c.setStrokeColor(ink)
    c.setFillColor(ink)
    c.setLineWidth(.32)
    c.line(0,0,b-a,0)
    for start,sign in [(0,1),(b-a,-1)]:
        path=c.beginPath()
        path.moveTo(start,0)
        path.lineTo(start+sign*3.4,.65)
        path.lineTo(start+sign*3.4,-.65)
        path.close()
        c.drawPath(path,fill=1,stroke=0)
    c.restoreState()
    if v: label(pos-2.1,(a+b)/2,t,True)
    else: label((a+b)/2,pos-2.1,t)

def width(x,z,b,side,t):
    for end in [z-b/2,z+b/2]:
        line_model(c,x,end,side+(2 if side>x else -2),end,ink,.24)
    dim(z-b/2,z+b/2,side,t,True)

def panel_line(c, x, y, width=208, color="#b6b6b6"):
    c.saveState()
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(0.25 * mm)
    c.line(x * mm, y * mm, (x + width) * mm, y * mm)
    c.restoreState()


c = canvas.Canvas(OUT, pagesize=PAGE, pageCompression=1)
c.setTitle("减速器装配草图定位模板（A1，1:1）")
c.setAuthor("第六组机械设计课程设计")

# Page border and drawing grid.
c.saveState()
c.setStrokeColor(HexColor("#555555"))
c.setLineWidth(0.35 * mm)
c.rect(12 * mm, 12 * mm, W - 24 * mm, H - 24 * mm, stroke=1, fill=0)
c.restoreState()
for x in range(20, 611, 5):
    c.saveState()
    c.setStrokeColor(HexColor("#d5d5d5" if x % 10 else "#bdbdbd"))
    c.setLineWidth((0.12 if x % 10 else 0.18) * mm)
    c.line(x * mm, 25 * mm, x * mm, 570 * mm)
    c.restoreState()
for y in range(25, 571, 5):
    c.saveState()
    c.setStrokeColor(HexColor("#d5d5d5" if y % 10 else "#bdbdbd"))
    c.setLineWidth((0.12 if y % 10 else 0.18) * mm)
    c.line(20 * mm, y * mm, 610 * mm, y * mm)
    c.restoreState()

wall=HexColor("#dae7ee")
for l,r in [(30,40),(560,570)]:
    rect_model(c,l,r,100,330,fill=wall)
for a,b in [(100,110),(320,330)]:
    for l,r in [(30,54),(106,204),(276,365),(455,570)]:
        rect_model(c,l,r,a,b,fill=wall,sw=.5)
bearings=[]
for x,D,B,name,journal,segments in [
 (80,52,15,'6304',20,[(-10,50,32),(50,102.5,20),(102.5,122.5,28),(122.5,177.5,30),(177.5,327.5,28),(327.5,347,20)]),
 (240,72,19,'6306',30,[(81,104.5,30),(104.5,125,38),(125,175,45),(175,205,45),(205,305,45),(305,325.5,38),(325.5,349,30)]),
 (410,90,20,'6210',50,[(81,105,50),(105,207.5,58),(207.5,302.5,60),(302.5,325,58),(325,400,50),(400,512,55)])]:
    for a,b,d in segments: rect_model(c,x-d/2,x+d/2,a,b,sw=.45)
    for z,a,b in [(95,75,110),(335,320,355)]:
        bearings.append((x,z,D,B,name))
        for sign in [-1,1]:
            edge=x+sign*D/2
            l,r=sorted([edge,edge+sign*13])
            rect_model(c,l,r,a,b,fill=wall,sw=.5)
            for h in range(a,b-6,4):line_model(c,l,h+6,r,h,HexColor('#7997aa'),.2)
            l,r=sorted([edge,x+sign*journal/2])
            rect_model(c,l,r,z-B/2,z+B/2,fill=white,sw=.5)
            for y in (z-B/2+2,z+B/2-2):line_model(c,l,y,r,y)
            c.circle(px((l+r)/2),py(z),(B/2-2)*mm)
        label(x+ D/2+26,z+2,name,size=3.6)
    line_model(c,x,-10,x,512,HexColor('#666666'),.22,(8,2,1,2))
    label(x,68,{80:'I',240:'II',410:'III'}[x])
rect_model(c,64,96,-10,50,sw=.45)
rect_model(c,382.5,437.5,400,512,sw=.45)
# Gear face envelopes, drawn to the addendum diameter in the transverse direction.
gears = [
    (80, 150, 57.459, 55, "z1"),
    (240, 150, 272.541, 50, "z2"),
    (240, 255, 78.407, 100, "z3"),
    (410, 255, 273.593, 95, "z4"),
]
for x, z, da, b, name in gears:
    rect_model(c, x - da / 2, x + da / 2, z - b / 2, z + b / 2,
               stroke=HexColor("#202020"), sw=0.65)
    d=[52.459,267.541,72.407,267.593][int(name[1])-1]
    for edge in (x-d/2,x+d/2):
        line_model(c,edge,z-b/2-3,edge,z+b/2+3,ink,.32,(7,1.5,1,1.5))
    idx=int(name[1])
    dim(x-d/2,x+d/2,z+8 if idx in (1,3) else z-5,f"d{idx} = Ø{d:.3f}")
    width(x+(-1 if idx%2 else 1)*da/2,z,b,[22,393,186,567][idx-1],f"b{idx} = {b}")
    label(x,z+(-10 if idx in (1,3) else 13),name,size=4)

for x,z,D,B,name in bearings:
    bore={80:20,240:30,410:50}[x]
    for edge in (x-bore/2,x+bore/2):
        line_model(c,edge,z-B/2,edge,z+B/2,black,.5)
    dim(x-bore/2,x+bore/2,z+3.4,f"Ø{bore}")

for x,a,b,d,model in [(80,-10,50,32,"LT6"),(410,400,512,55,"LT9")]:
    dim(x-d/2,x+d/2,(a+b)/2,f"Ø{d}")
    label(x,(a+b)/2+10,model)
    width(x+d/2,(a+b)/2,b-a,x+d/2+16,str(b-a))
for x,a,b,side in [(54,95,335,10)]:
    # span marks aligned with bearing midplanes
    for end in (a,b):
        line_model(c,x,end,side+(2 if side>x else -2),end,ink,.22)
    dim(a,b,side,f"{b-a:g}",True)
dim(80,240,42,"a1 = 160")
dim(240,410,42,"a2 = 170")
for x in (30,570): line_model(c,x,330,x,530,ink,.24)
dim(30,570,527,"W = 540")
width(570,215,230,583,"L = 230")
width(468,215,280,598,"280")

# Main drawing labels and notes.
txt(c, 24, 575, "俯视图   /   箱壁支承修订稿     1 / 2", 4.2)
txt(c, 24, 568, "中心距方向 x →     轴向 z ↓（由输入端指向输出端）", 2.8, HexColor("#333333"))
txt(c, 24, py(15) / mm, "输入端", 2.8, HexColor("#333333"))
txt(c, 24, py(500) / mm, "输出端", 2.8, HexColor("#333333"))



# Right-side dimension and guide panel.
panel_x = 620
panel_w = 208
c.saveState()
c.setStrokeColor(HexColor("#555555"))
c.setLineWidth(0.35 * mm)
c.rect(panel_x * mm, 25 * mm, panel_w * mm, 545 * mm, stroke=1, fill=0)
c.restoreState()

txt(c, panel_x + 5, 558, "减速器装配草图尺寸标注版", 4.8)
txt(c, panel_x + 5, 550, "A1 横向 · 1:1 · 2026-12-13", 3.2, HexColor("#333333"))
txt(c, panel_x + 5, 542, "按 100% 实际大小打印；先检查右下 100 mm 校验条。", 2.75)
panel_line(c, panel_x + 4, 537, panel_w - 8)

txt(c, panel_x + 5, 529, "中心距与箱体", 3.7)
txt(c, panel_x + 5, 521, "a1 = 160 mm；a2 = 170 mm；首末轴距 = 330 mm", 2.9)
txt(c, panel_x + 5, 513, "外廓 W×L = 540×230 mm，内腔 = 520×210 mm", 2.9)
txt(c, panel_x + 5, 505, "四周壁厚暂取 10 mm；横向齿顶净距约 11.3/13.2 mm", 2.8)
panel_line(c, panel_x + 4, 499, panel_w - 8)

txt(c, panel_x + 5, 491, "齿轮尺寸（分度圆直径 d / 齿宽 b）", 3.7)
rows = [
    ("z1 / I", "d=52.459   b=55    da=57.459"),
    ("z2 / II", "d=267.541  b=50    da=272.541"),
    ("z3 / II", "d=72.407   b=100   da=78.407"),
    ("z4 / III", "d=267.593  b=95    da=273.593"),
]
y = 483
for a, b in rows:
    txt(c, panel_x + 5, y, a, 2.9)
    txt(c, panel_x + 33, y, b, 2.85)
    y -= 7
panel_line(c, panel_x + 4, 453, panel_w - 8)

txt(c, panel_x + 5, 445, "轴承与支点", 3.7)
txt(c, panel_x + 5, 437, "I：6304 (20×52×15)，支点 z=95/335，轴颈直径20", 2.5)
txt(c, panel_x + 5, 430, "II：6306 (30×72×19)，支点 z=95/335，轴颈直径30", 2.55)
txt(c, panel_x + 5, 423, "III：6210 (50×90×20)，支点 z=95/335，轴颈直径50", 2.45)
txt(c, panel_x + 5, 416, "定位端：I-335、II-95、III-95；另一端游动。", 2.65)
panel_line(c, panel_x + 4, 410, panel_w - 8)

txt(c, panel_x + 5, 402, "轴段与联轴器", 3.7)
txt(c, panel_x + 5, 394, "输入：齿轮段直径30 / 挡肩28；LT6轴段直径32，Y孔长60", 2.55)
txt(c, panel_x + 5, 387, "中间：齿轮段直径45 / 挡肩38", 2.7)
txt(c, panel_x + 5, 380, "输出：齿轮段直径60 / 挡肩58；LT9轴段直径55，Y孔长112", 2.55)
txt(c, panel_x + 5, 373, "电机侧 LT6 孔直径38；机器侧暂按直径55，待接口确认。", 2.55)
panel_line(c, panel_x + 4, 367, panel_w - 8)

txt(c, panel_x + 5, 359, "轴向定位坐标 z (mm)", 3.7)
txt(c, panel_x + 5, 351, "z1/z2 中心 150；z3/z4 中心 255；z2-z3 端面间隙 30", 2.75)
txt(c, panel_x + 5, 344, "LT6 输入座 -10…50；座端面 75…355；LT9 输出座 400…512", 2.65)
txt(c, panel_x + 5, 337, "齿宽范围按图中矩形；轴肩/轮毂细节仍待装配草图迭代。", 2.65)
panel_line(c, panel_x + 4, 331, panel_w - 8)

txt(c, panel_x + 5, 323, "转画与复核提示", 3.7)
notes = [
    "1. 先描轴线和中心距，再描齿轮、轴承与箱体内外轮廓。",
    "2. 齿轮矩形按齿顶圆 da 包络；分度圆按蓝色点划线标注。",
    "3. 齿顶圆包络在啮合处相交属示意，中心距按分度圆。",
    "4. 斜线为座孔两侧箱体材料，座孔直径依次为 52、72、90。",
    "5. 两处轴伸大于轴承孔，装入路径未解决，暂勿定稿。",
    "6. 轴颈和轴段尺寸为候选；根据手绘空间复核后同步改计算稿。",
]
y = 315
for line in notes:
    txt(c, panel_x + 5, y, line, 2.65)
    y -= 7

panel_line(c, panel_x + 4, 270, panel_w - 8)
txt(c, panel_x + 5, 262, "线型：外廓粗实线；内壁细虚线；中心线点划线。", 2.7)
txt(c, panel_x + 5, 254, "该 PDF 是定位底稿，不替代课程要求的坐标纸手绘件。", 2.7)
txt(c, panel_x + 5, 246, "草图定稿前须复核 第一次提交中的齿向载荷系数。", 2.7)

txt(c,625,225,"图中尺寸单位为 mm",4,ink)
txt(c,625,215,"蓝色尺寸线标出轴颈、联轴器安装段、齿宽和分度圆直径。",3.2)
txt(c,625,206,"三轴跨距均为 240。箱体含座长 280，主体长 230。",3.2)
txt(c,625,197,"两处啮合的分度线重合。齿顶轮廓用黑色粗实线表示。",3.2)
# Scale calibration bar: exactly 100 mm long in page coordinates.
bar_x, bar_y = panel_x + 8, 55
c.saveState()
c.setStrokeColor(black)
c.setLineWidth(0.7 * mm)
c.line(bar_x * mm, bar_y * mm, (bar_x + 100) * mm, bar_y * mm)
c.line(bar_x * mm, (bar_y - 2) * mm, bar_x * mm, (bar_y + 2) * mm)
c.line((bar_x + 100) * mm, (bar_y - 2) * mm, (bar_x + 100) * mm, (bar_y + 2) * mm)
c.restoreState()
txt(c, bar_x, bar_y + 4, "校验条（打印后量取应为 100 mm）", 2.7)
txt(c, bar_x, bar_y - 7, "打印缩放不为 100% 时，不可直接按图转画。", 2.5, HexColor("#444444"))

# Compact title block.
panel_line(c, panel_x + 4, 43, panel_w - 8)
txt(c, panel_x + 5, 34, "项目：两级斜齿圆柱齿轮减速器（第六组，方案2）", 2.7)
txt(c, panel_x + 5, 27, "版本：第二次提交前的定位候选；阶段 02/03 复核中", 2.7)

c.showPage()
c.setLineWidth(.35*mm)
c.rect(12*mm,12*mm,W-24*mm,H-24*mm)
for x in range(20,611,5): line_model(c,x-20,-10,x-20,535,HexColor('#dddddd'),.12)
for z in range(-10,536,5): line_model(c,0,z,590,z,HexColor('#dddddd'),.12)
txt(c,24,575,"主视图   /   箱体与齿轮定位辅助图     2 / 2",4.5)
# Tangent roof, circular end caps and a flat sump.
for left,right,r,base in [(30,570,160,460),(40,560,150,440)]:
    c.setLineWidth((.65 if r==160 else .4)*mm)
    c.arc(px(410-r),py(260+r),px(410+r),py(260-r),0,90)
    line_model(c,left,260-r,410,260-r,sw=.55)
    line_model(c,left,260-r,left,260,sw=.55)
    line_model(c,left,260,left,base,sw=.55)
    line_model(c,left,base,right,base,sw=.55)
    line_model(c,right,260,right,base,sw=.55)
line_model(c,18,260,584,260,sw=.26,dash=(9,2,1,2))
for x in (80,240,410):
    line_model(c,x,66,x,499,sw=.26,dash=(9,2,1,2))
for i,(x,z,da,b,name) in enumerate(gears):
    d=[52.459,267.541,72.407,267.593][i]
    for dia,col,dash in [(da,black,[]),(d,ink,[7*mm,2*mm,1*mm,2*mm])]:
        c.saveState()
        c.setStrokeColor(col)
        c.setLineWidth((.5 if not dash else .3)*mm)
        c.setDash(dash)
        c.circle(px(x),py(260),dia/2*mm)
        c.restoreState()
    if i!=1: label(x+10,274,name)
    if i==1: label(x-62,180,name)
dim(80,240,488,'a1 = 160')
dim(240,410,488,'a2 = 170')
width(570,360,200,583,'H = 200')
width(410,418.39825,43.2035,451,'43.20')
dim(30,570,516,'W = 540')
for x in (30,570): line_model(c,x,460,x,519,ink,.24)
c.rect(620*mm,25*mm,208*mm,545*mm)
for n,t in enumerate(["主视图   /   轴向观察","第六组    方案 2     A1    1:1    单位 mm","和第一页共用三条轴线。按同一横坐标上下对齐。","黑色实线为齿顶圆，蓝色点划线为分度圆。","中间轴两个齿轮同心，两级齿轮沿轴向错开。","齿轮          分度圆直径          齿顶圆直径","z1                 52.459                    57.459","z2               267.541                  272.541","z3                 72.407                    78.407","z4               267.593                  273.593","箱体高度试取值","中心高 H = 200，底厚 20，盖壁厚 10。","低速大齿轮齿顶圆半径为 136.7965。","油池底面净距 = 200 - 20 - 136.7965 = 43.20。","第二次讲解第 6 页给出 30 至 50 mm 的参考范围。","本图用于核对高度，箱盖外形及底厚待结构设计确定。","两页按实际大小打印，校验条应为 100 mm。"]):
    txt(c,628,550-17*n,t,5 if n in (0,5,10) else 3.5,ink if n in (0,5,10) else black)
line_model(c,610,500,710,500,sw=.7)
for x in [610,710]: line_model(c,x,498,x,502,sw=.7)

c.save()
print(OUT)
