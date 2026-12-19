from pathlib import Path
p=Path('tmp/generate_02_template.py')
s=p.read_text()
s=s[:s.index('for a,b in [(100,110)')]+'''for a,b in [(100,110),(320,330)]:
    for l,r in [(30,44),(116,200),(280,355),(465,570)]:
        rect_model(c,l,r,a,b,fill=wall,sw=.5)
bearings=[]
cap=HexColor('#b4d9c8')
def pair(x,d,D,a,b,fill):
    for side in (-1,1):
        l,r=sorted((x+side*d/2,x+side*D/2))
        rect_model(c,l,r,min(a,b),max(a,b),fill=fill,sw=.36)
for x,D,B,name,journal,segments,F,bolt,n in [
 (80,72,17,'6207',35,[(-10,50,32),(50,103.5,35),(103.5,122.5,42),(122.5,177.5,46.209),(177.5,326.5,42),(326.5,350,35)],100,86,4),
 (240,80,21,'6307',35,[(79,127,35),(127,175,45),(175,205,54),(205,303,45),(303,351,35)],110,94,4),
 (410,110,22,'6212',60,[(79,106,60),(106,118,70),(118,190,50),(190,207.5,85),(207.5,300.5,75),(300.5,400,60),(400,512,55)],150,130,6)]:
    for a,b,d in segments: rect_model(c,x-d/2,x+d/2,a,b,sw=.48)
    if x==240:
        for a,b,d in [(105.5,115,44),(115,125,54),(305,315,54),(315,324.5,44)]:pair(x,35,d,a,b,HexColor('#eddabd'))
    if x==410:
        pair(x,60,85,302.5,313,HexColor('#eddabd'))
        pair(x,60,70,313,324,HexColor('#eddabd'))
    for z,a,b in [(95,75,110),(335,320,355)]:
        bearings.append((x,z,D,B,name))
        top=z==95
        face=75 if top else 355
        sign=1 if top else -1
        fixed=(x==80)!=top
        thru=(x==80 and top) or (x==410 and not top)
        thickness=10 if x==410 else 8
        y=face-sign*thickness
        inner=z-sign*B/2
        rim={80:62,240:70,410:98}[x]
        pair(x,D,F,a,b,wall)
        for side in (-1,1):
            l,r=sorted((x+side*D/2,x+side*F/2))
            for h in range(a,b-6,4):line_model(c,l,h+6,r,h,HexColor('#7997aa'),.2)
            l,r=sorted((x+side*journal/2,x+side*D/2))
            rect_model(c,l,r,z-B/2,z+B/2,fill=white,sw=.5)
            for v in (z-B/2+2,z+B/2-2):line_model(c,l,v,r,v)
            c.circle(px((l+r)/2),py(z),min((r-l)/2-1,B/2-2)*mm)
        if fixed:pair(x,rim,D,z+sign*B/2,110 if top else 320,wall)
        pair(x,rim,D,face,inner-(0 if fixed else .5)*sign,cap)
        hole=(52 if x==80 else 80) if thru else 0
        pair(x,hole,F,y,face,cap)
        if thru: pair(x,journal,hole,y,face,HexColor('#dd9f75'))
        label(x+F/2+12,z-4,name,size=3.5)
        label(x+F/2+12,z+5,('OPEN' if thru else 'CAP'),size=3.1)
    line_model(c,x,-10,x,512,HexColor('#666666'),.22,(8,2,1,2))
    label(x,56,{80:'I',240:'II',410:'III'}[x])
for x,z,b,l in [(80,20,10,56),(240,150,14,45),(240,255,14,90),(410,255,20,90),(410,456,16,110)]:
    c.saveState()
    c.setDash(4,2)
    c.roundRect(px(x-b/2),py(z+l/2),b*mm,l*mm,(0 if l==110 else b/2)*mm)
    c.restoreState()
''' +s[s.index('# Gear face'):]
s=s.replace('80:20,240:30,410:50','80:35,240:35,410:60').replace('54,95,335,10','44,95,335,10').replace('width(468,215,280,598,"280")','width(485,215,280,598,"280")').replace('6304 (20×52×15)','6207 (35×72×17)').replace('6306 (30×72×19)','6307 (35×80×21)').replace('6210 (50×90×20)','6212 (60×110×22)').replace('轴颈直径20','轴颈直径35').replace('轴颈直径30','轴颈直径35').replace('轴颈直径50','轴颈直径60').replace('齿轮段直径30 / 挡肩28；LT6轴段直径32，Y孔长60','整体齿轮轴，挡肩42，LT6轴段直径32，J1孔长60').replace('齿轮段直径45 / 挡肩38','两段直径45，中央轴环54，两侧阶梯套筒').replace('齿轮段直径60 / 挡肩58','齿轮段直径75，轴环85').replace('52、72、90','72、80、110').replace('两处轴伸大于轴承孔，装入路径未解决，暂勿定稿。','绿色为端盖，橙色为双唇密封圈，浅棕色为套筒。').replace('轴颈和轴段尺寸为候选；根据手绘空间复核后同步改计算稿。','OPEN 为透盖，CAP 为闷盖。上排 A 端，下排 B 端。').replace('轴肩/轮毂细节仍待装配草图迭代。','输出轴避让段直径50，轴向范围118…190。').replace('内壁细虚线','键槽虚线').replace('草图定稿前须复核 第一次提交中的齿向载荷系数。','含端盖最大轴向长度 300 mm，不含轴伸与紧固件。').replace('第二次提交前的定位候选；阶段 02/03 复核中','第二次提交 · 箱壁支承及端盖方案').replace('箱壁支承修订稿','轴系与端盖')
s=s.replace('# Scale calibration', '''txt(c,625,180,"端盖正投影与螺钉位置    1:2",4,ink)
from math import cos,sin
for x,F,pc,n,caption in [(650,100,86,4,"I   4-M6"),(711,110,94,4,"II   4-M6"),(784,150,130,6,"III   6-M8")]:
    y=126
    c.setLineWidth(.35*mm)
    c.circle(x*mm,y*mm,F/4*mm)
    c.saveState()
    c.setDash(5,2)
    c.circle(x*mm,y*mm,pc/4*mm)
    c.line((x-F/4-2)*mm,y*mm,(x+F/4+2)*mm,y*mm)
    c.restoreState()
    for j in range(n):
        t=(2*j+1)*pi/n
        c.circle((x+pc/4*cos(t))*mm,(y+pc/4*sin(t))*mm,(1.65 if n==4 else 2.25)*mm)
    txt(c,x-18,81,caption+"   PCD "+str(pc),3.3)
txt(c,625,71,"透盖密封圈    FB 35×52×8  /  FB 60×80×8",3)
# Scale calibration''')
s=s.replace('dim(80,240,488', '''for x,diam,opening in [(80,100,35),(240,110,0),(410,150,0)]:
    c.setLineWidth(.45*mm)
    c.circle(px(x),py(260),diam/2*mm)
    if opening:c.circle(px(x),py(260),opening/2*mm)
    for j in range(4 if x!=410 else 6):
        t=(2*j+1)*pi/(4 if x!=410 else 6)
        r={80:43,240:47,410:65}[x]
        c.circle(px(x+r*cos(t)),py(260+r*sin(t)),(3.3 if x!=410 else 4.5)*mm)
txt(c,625,192,"从 A 端观察，端盖与内部齿轮作透明叠示。",3.4)
dim(80,240,488''')
Path('tmp/submit_view.py').write_text(s)
