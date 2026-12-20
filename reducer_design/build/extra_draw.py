from draw import Sheet
from pathlib import Path
import math as m
def gear_sheet(out,name,z,mn,beta,bore,key,t2,hub,rim,web,width,hand):
 s=Sheet(594,420,name+'  零件图');s.title(name,'1:2')
 d=mn*z/m.cos(m.radians(beta));da=d+2*mn;df=d-2.5*mn;scale=.5
 cx,cy=120,245
 for r,lay in [(da/2,'轮廓'),(d/2,'中心线'),(df/2,'细线')]:s.circle((cx,cy),r*scale,lay)
 if hub:
  for r in [hub,rim]:s.circle((cx,cy),r*scale,'轮廓')
 a=key/2*scale; r=bore/2*scale
 delta=m.degrees(m.asin(a/r));s.ms.add_arc((cx,cy),r,90+delta,90-delta,dxfattribs={'layer':'轮廓'})
 s.poly([(cx-a,cy+m.sqrt(r*r-a*a)),(cx-a,cy+(bore/2+t2)*scale),(cx+a,cy+(bore/2+t2)*scale),(cx+a,cy+m.sqrt(r*r-a*a))])
 s.center((cx-da/4-6,cy),(cx+da/4+6,cy));s.center((cx,cy-da/4-6),(cx,cy+da/4+6))
 # 轴向截面，以齿顶、齿根和轮体表达
 x=285; yy=245; w=width*.5;rr=da/4;rb=bore/4
 def rect(x0,x1,y0,y1):s.rect(x+x0,yy+y0,x+x1,yy+y1)
 if hub:
  for sg in [-1,1]:
   ranges=[(0,w,rb,hub/2),(0,w,rim/2,rr),((w-web*.5)/2,(w+web*.5)/2,hub/2,rim/2)]
   for a,b,ri,ro in ranges:
    lo,hi=sorted([sg*ri*.5,sg*ro*.5]);rect(a,b,lo,hi)
 else:
  for sg in [-1,1]:
   lo,hi=sorted([sg*rb,sg*rr]);rect(0,w,lo,hi)
 s.center((x-10,yy),(x+w+10,yy));s.dim((x,yy+rr),(x+w,yy+rr),yy+rr+12,label=f'{width:g}')
 s.txt('端视  常规齿轮画法',35,340,4);s.txt('轴向剖视',285,340,4)
 s.txt(f'齿数 {z}   法向模数 {mn:g}   压力角 20°   {hand}旋',25,105,4)
 s.txt(f'螺旋角 {beta:.6f}°   分度圆 Ø{d:.3f}   齿顶圆 Ø{da:.3f}   齿根圆 Ø{df:.3f}',25,94,3.5)
 s.txt(f'齿宽 {width:g}   孔 Ø{bore:g} H7   键槽宽 {key:g}，毂槽深 {t2:g}',25,83,3.5)
 if hub:s.txt(f'轮毂 Ø{2*hub:g}   轮缘内径 Ø{2*rim:g}   腹板厚 {web:g}，两侧对称',25,72,3.5)
 else:s.txt('实心轮体，齿宽方向全长保留齿根截面。',25,72,3.5)
 s.txt('零变位，精度 8 级。齿根圆角按刀具形成，轮体过渡 R3。',25,60,3.5)
 s.txt('键槽贯通；孔与轴配合见尺寸说明。',25,49,3.5)
 s.save(out/(name+'.dxf'))
def sleeve_sheet(out,name,segs):
 s=Sheet(297,210,name+'  零件图');s.title(name,'1:1')
 z0=segs[0][0];x=35;yc=123
 for lo,hi,ro,ri in segs:
  for sg in [-1,1]:
   a,b=sorted([sg*ri,sg*ro]);s.rect(x+lo-z0,yc+a,x+hi-z0,yc+b)
  s.dim((x+lo-z0,yc+ro),(x+hi-z0,yc+ro),165)
 s.center((x-8,yc),(x+segs[-1][1]-z0+8,yc))
 s.txt('轴向剖面',25,181,3.5)
 for j,(lo,hi,ro,ri) in enumerate(segs):
  s.txt(f'段{j+1}  Ø{2*ro:g} / Ø{2*ri:g}，长 {hi-lo:g}',25,88-j*10,3.5)
 s.txt('内孔 H7；两端倒角 0.5×45°。',25,48,3.3)
 s.txt('材料 45 钢，正火。',25,39,3.3)
 s.save(out/(name+'.dxf'))
def cap_sheet(out,name,od,D,pc,n,ang,inner,dep,th,opened,seal,throat,relief):
 s=Sheet(297,210,name+'  零件图');s.title(name,'1:2')
 cx,cy=70,115;k=.5
 s.circle((cx,cy),od*k/2)
 if opened:s.circle((cx,cy),seal*k/2)
 if opened:s.circle((cx,cy),throat*k/2,'细线')
 s.circle((cx,cy),pc*k/2,'中心线')
 for j in range(n):
  a=m.radians(ang+360*j/n);s.circle((cx+pc*k/2*m.cos(a),cy+pc*k/2*m.sin(a)),(3.3 if n==4 else 4.5)*k)
 s.center((cx-od/4-4,cy),(cx+od/4+4,cy));s.center((cx,cy-od/4-4),(cx,cy+od/4+4))
 x=150;y=115
 # 向右为止口伸入方向
 s.rect(x,y-od/4,x+th*k,y+od/4)
 for sg in [-1,1]:
  r=(D-.2)*k/2;ri=inner*k/2
  a,b=sorted([sg*r,sg*ri]);s.rect(x+th*k,y+a,x+(th+dep)*k,y+b)
  if opened:
   a,b=sorted([sg*seal*k/2,sg*throat*k/2]);s.line((x,y+a),(x+8*k,y+a),'细线')
 s.center((x-5,y),(x+(th+dep)*k+5,y))
 s.txt('端面',30,166,3.5);s.txt('轴向剖视',150,166,3.5)
 s.txt(f'凸缘 Ø{od:g}×{th:g}，止口 Ø{D-.2:g}×{dep:g}，内孔 Ø{inner:g}',20,66,3.2)
 s.txt(f'{n} 孔均布，分布圆 Ø{pc:g}，首孔 {ang:g}°，通孔 Ø{6.6 if n==4 else 9:g}',20,56,3.2)
 if opened:s.txt(f'油封孔 Ø{seal:g}×8，通孔 Ø{throat:g}；油封朝箱内。',20,46,3.2)
 else:s.txt(f'端面内侧避让孔 Ø{relief:g}，深度见尺寸说明。',20,46,3.2)
 s.txt('材料 HT200，配合止口及端面加工。',20,37,3.2)
 s.save(out/(name+'.dxf'))
def generate(out):
 out=Path(out)/'CAD图纸'/'补充零件图';out.mkdir(exist_ok=True)
 b1=17.61243907035;b2=17.64721455045
 gear_sheet(out,'齿轮2_高速大轮',102,2.5,b1,45,14,3.8,45,115,14,50,'右')
 gear_sheet(out,'齿轮3_低速小轮',23,3,b2,45,14,3.8,0,0,0,100,'右')
 gear_sheet(out,'齿轮4_低速大轮',85,3,b2,75,20,4.9,60,115,20,95,'左')
 for name,segs in [
 ('隔套01_输入左',[(50,86.5,21,16)]),('隔套02_输入右',[(343.5,350,21,17.5)]),
 ('隔套03_中间左外',[(79,84.5,22,17.5)]),('隔套04_中间左内',[(105.5,115,22,17.5),(115,125,27,17.5)]),
 ('隔套05_中间右内',[(305,315,27,17.5),(315,324.5,22,17.5)]),('隔套06_中间右外',[(345.5,351,22,17.5)]),
 ('隔套07_输出左',[(79,84,35,30)]),('隔套08_输出右内',[(302.5,313,42.5,30),(313,324,35,30)]),
 ('隔套09_输出右外密封套',[(346,351,35,30),(351,355,35,27.5),(355,400,30,27.5)])]:
  sleeve_sheet(out,name,segs)
 for n,od,D,pc,num,ang,inner,dep,th,op,seal,throat,rel in [
 ('端盖1A',100,72,86,4,45,62,11,12,True,62,46,0),
 ('端盖1B',100,72,86,4,45,62,11.5,8,False,0,0,46),
 ('端盖2A',110,80,94,4,45,70,9.5,8,False,0,0,50),
 ('端盖2B',110,80,94,4,45,70,9,8,False,0,0,50),
 ('端盖3A',150,110,130,6,30,98,9,10,False,0,0,78),
 ('端盖3B',150,110,130,6,30,98,8.5,14,True,80,64,0)]:
  cap_sheet(out,n,od,D,pc,num,ang,inner,dep,th,op,seal,throat,rel)


def accessory_sheets(root):
 out=Path(root)/'CAD图纸'/'补充零件图'
 for name,od,t,th in [('压板_输入左',40,6,8),('压板_输入右',44,6,8),('压板_中间轴',46,6,8),('压板_输出左',74,8,10),('压板_输出右',64,8,10)]:
  s=Sheet(297,210,name+'  零件图');s.title(name,'1:1')
  cx,cy=75,112
  for r in [od/2,(th+0.8)/2,th*1.05]:s.circle((cx,cy),r)
  s.center((cx-od/2-4,cy),(cx+od/2+4,cy));s.center((cx,cy-od/2-4),(cx,cy+od/2+4))
  x=155;r=od/2;rh=(th+0.8)/2;head=th*1.05;depth=head-rh
  for sg in [-1,1]:
   s.poly([(x,cy+sg*r),(x+t,cy+sg*r),(x+t,cy+sg*rh),(x+depth,cy+sg*rh),(x,cy+sg*head)],'轮廓')
  s.center((x-5,cy),(x+t+10,cy));s.dim((x,cy+r),(x+t,cy+r),cy+r+12,label=str(t))
  s.txt(f'外径 Ø{od}，厚 {t}，通孔 Ø{th+0.8:g}',20,58,3.4)
  s.txt(f'90° 沉孔大端 Ø{2*th*1.05:g}，配 M{th} 沉头螺钉。',20,47,3.4)
  s.txt('材料 45 钢，去毛刺。',20,38,3.2);s.save(out/(name+'.dxf'))
 for name,th,gasket in [('视孔盖',8,False),('视孔密封垫',1,True)]:
  s=Sheet(420,297,name+'  零件图');s.title(name,'1:1')
  x,y=45,82
  s.rect(x,y,x+255,y+175);s.rect(x+15,y+15,x+240,y+160)
  # 盖板不开内窗，密封垫才有内窗
  if not gasket:
   # 用独立图层标识视孔的安装投影
   s.doc.layers.new('安装参考',dxfattribs={'color':8})
   for e in list(s.ms):
    if e.dxftype()=='LWPOLYLINE':
     pts=list(e.get_points('xy'))
     if len(pts)==4 and abs(pts[0][0]-(x+15))<.01:e.dxf.layer='安装参考'
   s.circle((x+225,y+145),8)
  for xx in [x+7,x+248]:
   for zz in [y+5,y+70,y+135,y+170]:s.circle((xx,zz),3.3 if gasket else 3.3)
  s.dim((x,y),(x+255,y),65,label='255');s.dim((x,y),(x,y+175),30,True,label='175')
  s.txt('孔中心距左边 7 / 248，距下边 5 / 70 / 135 / 170。',25,54,3.3)
  s.txt('厚 1，内开口 225×145。' if gasket else '厚 8，中心 X=225、Y=145 处 M16×1.5；灰线为箱体视孔。',25,43,3.3)
  s.save(out/(name+'.dxf'))
if __name__=='__main__':
 root=Path(__file__).resolve().parent
 generate(root)
 accessory_sheets(root)
