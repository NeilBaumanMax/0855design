from pathlib import Path
p=Path('tmp/generate_02_template.py')
s=p.read_text()
s=s[:s.index('# Outer and inner')]+'''wall=HexColor("#dae7ee")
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
''' +s[s.index('# Gear face'):]
s=s.replace('[(54,107.5,192.5,10),(204,95,345,161),(455,190,320,491)]','[(54,95,335,10)]').replace('x,395,x,530','x,330,x,530').replace('width(570,225,340,583,"L = 340")','width(570,215,230,583,"L = 230")\nwidth(468,215,280,598,"280")').replace('598,"280"','598,"280"').replace('width(468,215,280,598','width(468,215,280,598')
s=s.replace('598,"280"','598,"280"').replace('540×340 mm；内腔 = 520×320','540×230 mm，内腔 = 520×210').replace('107.5/192.5','95/335').replace('95/345','95/335').replace('190/320','95/335').replace('I-107.5、II-95、III-320','I-335、II-95、III-95').replace('箱体端面 55…395','座端面 75…355').replace('85、250、130 分别为三根轴的轴承支点距。','三轴跨距均为 240。箱体含座长 280，主体长 230。').replace('轴承、联轴器外形和箱体凸台/螺栓/拆装空间待补。','斜线为座孔两侧箱体材料，座孔直径依次为 52、72、90。').replace('油池底面间隙须由后续正交视图核对，模板不表示油面。','两处轴伸大于轴承孔，装入路径未解决，暂勿定稿。').replace('轴系尺寸定位','箱壁支承修订稿').replace('for x in (30,570): line_model(c,x,330,x,530','for x in (30,570): line_model(c,x,330,x,530')
s=s.replace('width(468,215,280,598,"280")','width(468,215,280,598,"280")')
p.write_text(s)
