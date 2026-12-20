"""第六组两级斜齿减速器；坐标与说明书一致，单位 mm。需要 cadquery、ezdxf。"""
import cadquery as c, math as m, json, os, time
from pathlib import Path
OUT=Path(__file__).resolve().parent
for d in ['STEP/零件','STEP/标准件示意','CAD图纸']: (OUT/d).mkdir(parents=True,exist_ok=True)
V=c.Vector
def box(x0,x1,y0,y1,z0,z1):
 return c.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
def cyl(r,z0,z1,x=0,y=0):
 return c.Solid.makeCylinder(r,z1-z0,V(x,y,z0),V(0,0,1))
def axis_cyl(r,length,p,d): return c.Solid.makeCylinder(r,length,V(*p),V(*d))
def union(a,b): return a.fuse(b).clean()
def cut(a,b): return a.cut(b).clean()
def ring(ro,ri,z0,z1,x=0,y=0): return cut(cyl(ro,z0,z1,x,y),cyl(ri,z0-1,z1+1,x,y))
def keycut(s,x,r,z0,z1,b,t,rounded=True):
 # 平键槽的长度为端到端尺寸，槽底距轴心 r-t
 if rounded:
  a=box(x-b/2,x+b/2,r-t,r+2,z0+b/2,z1-b/2)
  a=union(a,axis_cyl(b/2,t+2,(x,r-t,z0+b/2),(0,1,0)))
  a=union(a,axis_cyl(b/2,t+2,(x,r-t,z1-b/2),(0,1,0)))
 else: a=box(x-b/2,x+b/2,r-t,r+2,z0,z1)
 return cut(s,a)
def axial_hole(s,x,z,sign,r,depth):
 lo=min(z,z+sign*depth); hi=max(z,z+sign*depth)
 return cut(s,cyl(r,lo,hi,x))
def gear(z,mn,beta,b,hand,x,zc,phase):
 beta=m.radians(beta); at=m.atan(m.tan(m.radians(20))/m.cos(beta))
 rp=mn*z/(2*m.cos(beta)); rb=rp*m.cos(at); ra=rp+mn; rf=rp-1.25*mn
 def inv(a): return m.tan(a)-a
 def half(r): return m.pi/(2*z)+inv(at)-inv(m.acos(min(1,rb/r)))-0.02/rp
 def pt(r,a): return V(r*m.cos(a),r*m.sin(a),0)
 def arc(r,a,b): return c.Edge.makeThreePointArc(pt(r,a),pt(r,(a+b)/2),pt(r,b))
 edges=[]; root=max(rf,rb); h=half(root); ht=half(ra)
 for k in range(z):
  a=2*m.pi*k/z
  if rf<rb: edges.append(c.Edge.makeLine(pt(rf,a-h),pt(rb,a-h)))
  edges.append(c.Edge.makeSpline([pt(root+(ra-root)*j/7,a-half(root+(ra-root)*j/7)) for j in range(8)]))
  edges.append(arc(ra,a-ht,a+ht))
  edges.append(c.Edge.makeSpline([pt(ra-(ra-root)*j/7,a+half(ra-(ra-root)*j/7)) for j in range(8)]))
  if rf<rb: edges.append(c.Edge.makeLine(pt(rb,a+h),pt(rf,a+h)))
  edges.append(arc(rf,a+h,a+2*m.pi/z-h))
 wire=c.Wire.assembleEdges(edges)
 twist=hand*b*m.tan(beta)/rp*180/m.pi
 s=c.Solid.extrudeLinearWithRotation(wire,[],(0,0,0),(0,0,b),twist)
 return s.rotate((0,0,0),(0,0,1),phase-twist/2).translate((x,0,zc-b/2))
B1=m.degrees(m.acos(305/320)); B2=m.degrees(m.acos(324/340))
print('齿形',flush=True)
g1=gear(20,2.5,B1,55,-1,80,150,0)
g2=gear(102,2.5,B1,50,1,240,150,180+180/102)
g3=gear(23,3,B2,100,1,240,255,0)
g4=gear(85,3,B2,95,-1,410,255,180+180/85)
# 2、4号轮端面挖腹板，保留轮缘与轮毂
for n,s,x,z0,z1,ro,ri,web in []: pass
def web_relief(s,x,z0,z1,ro,ri,web):
 mid=(z0+z1)/2
 return cut(cut(s,ring(ro,ri,z0-1,mid-web/2,x)),ring(ro,ri,mid+web/2,z1+1,x))
g2=web_relief(g2,240,125,175,115,45,14)
g4=web_relief(g4,410,207.5,302.5,115,60,20)
for k,s in [(2,g2),(3,g3),(4,g4)]:
 x,rb,b,t,z0,z1={2:(240,22.5,14,3.8,125,175),3:(240,22.5,14,3.8,205,305),4:(410,37.5,20,4.9,207.5,302.5)}[k]
 s=cut(s,cyl(rb,z0-1,z1+1,x))
 s=cut(s,box(x-b/2,x+b/2,0,rb+t,z0-1,z1+1))
 if k==2:g2=s
 if k==3:g3=s
 if k==4:g4=s
def shaft(x,segments):
 s=None
 for z0,z1,r in segments:
  t=cyl(r,z0,z1,x)
  s=t if s is None else union(s,t)
 return s
s1=shaft(80,[(-10,86.5,16),(86.5,103.5,17.5),(103.5,122.5,21),(177.5,326.5,21),(326.5,343.5,17.5),(343.5,350,17.5)])
s1=union(s1,g1)
s1=keycut(s1,80,16,-8,48,10,5)
s1=axial_hole(s1,80,-10,1,3.4,20);s1=axial_hole(s1,80,350,-1,3.4,20)
s2=shaft(240,[(79,127,17.5),(127,175,22.5),(175,205,27),(205,303,22.5),(303,351,17.5)])
s2=keycut(s2,240,22.5,128.5,173.5,14,5.5)
s2=keycut(s2,240,22.5,210,300,14,5.5)
for z,sg in [(79,1),(351,-1)]:s2=axial_hole(s2,240,z,sg,3.4,20)
s3=shaft(410,[(79,106,30),(106,118,35),(118,190,25),(190,207.5,42.5),(207.5,300.5,37.5),(300.5,350,30),(350,512,27.5)])
s3=keycut(s3,410,37.5,208.75,298.75,20,7.5)
s3=keycut(s3,410,27.5,402,512,16,6,False)
s3=axial_hole(s3,410,79,1,4.25,22);s3=axial_hole(s3,410,512,-1,4.25,22)
print('箱体',flush=True)
housing=box(30,570,-200,170,100,330)
housing=cut(housing,box(40,560,-180,160,110,320))
# 箱体剖分凸缘
flange=cut(box(5,595,-8,8,75,355),box(30,570,-9,9,100,330))
housing=union(housing,flange)
for x,r in [(80,52),(240,57),(410,77)]:
 for a,b in [(75,110),(320,355)]: housing=union(housing,cyl(r,a,b,x))
for a,b in [(10,60),(540,590)]:
 housing=union(housing,box(a,b,-200,-188,75,355))
# 外侧加强筋，三角形截面沿 z 拉伸
def rib_xy(points,z0,z1):
 return c.Workplane('XY').polyline(points).close().extrude(z1-z0).val().translate((0,0,z0))
for z in [145,255]:
 for pts in [[(30,15),(30,135),(12,15)],[(570,15),(570,135),(588,15)],[(30,-188),(30,-25),(12,-188)],[(570,-188),(570,-25),(588,-188)]]:
  housing=union(housing,rib_xy(pts,z,z+8))
# 轴承座孔及内侧挡肩；游动端内侧另留 0.5
bearings=[(80,35,72,17,62,'B'),(240,35,80,21,70,'A'),(410,60,110,22,98,'A')]
for x,d,D,B,should,loc in bearings:
 a0=95-B/2; a1=95+B/2; b0=335-B/2; b1=335+B/2
 ai=a1+(0.5 if loc=='B' else 0); bi=b0-(0.5 if loc=='A' else 0)
 for r,lo,hi in [(D/2,74,ai),(should/2,ai,110.01),(should/2,319.99,bi),(D/2,bi,356)]:
  housing=cut(housing,cyl(r,lo,hi,x))
# 剖分螺栓通孔与定位销锥孔
bolts=[(x,z) for x in [20,580] for z in [120,185,235,310]]+[(x,z) for z in [87,343] for x in [155,320,515]]
for x,z in bolts: housing=cut(housing,axis_cyl(5.5,18,(x,-9,z),(0,1,0)))
pins=[(20,160),(580,280)]
for x,z in pins: housing=cut(housing,c.Solid.makeCone(4,4.16,16,V(x,-8,z),V(0,1,0)))
# 启盖螺孔，名义底径用简化孔表示
for x in [20,580]: housing=cut(housing,axis_cyl(4.2,8,(x,0,215),(0,1,0)))
# 端盖螺孔采用螺纹公称径简化
capdata=[(80,100,86,4,45,6,8,62,11,11.5),(240,110,94,4,45,6,8,70,9.5,9),(410,150,130,6,30,8,10,98,9,8.5)]
for x,od,pc,n,ang,sz,th,inner,pa,pb in capdata:
 for j in range(n):
  a=m.radians(ang+360*j/n); xx=x+pc/2*m.cos(a); yy=pc/2*m.sin(a)
  housing=cut(housing,cyl(sz/2,75,91,xx,yy))
  housing=cut(housing,cyl(sz/2,339,355,xx,yy))
# 油位观察口与放油孔凸台
housing=union(housing,axis_cyl(18,15,(570,-124,210),(1,0,0)))
housing=cut(housing,axis_cyl(10,26,(559,-124,210),(1,0,0)))
housing=union(housing,axis_cyl(16,12,(18,-172,295),(1,0,0)))
housing=cut(housing,axis_cyl(8,23,(17,-172,295),(1,0,0)))
# 地脚孔贯穿底脚
for x in [35,565]:
 for z in [90,340]: housing=cut(housing,axis_cyl(9,14,(x,-201,z),(0,1,0)))
# 视孔，盖板及通气器另建
housing=cut(housing,box(90,315,159,172,130,275))
for x in [82,323]:
 for z in [120,185,250,285]: housing=cut(housing,axis_cyl(3,10,(x,160,z),(0,1,0)))
# 起吊耳
for x in [50,520]:
 lug=box(x-12,x+12,170,190,204,216)
 lug=union(lug,axis_cyl(12,12,(x,190,204),(0,0,1)))
 lug=cut(lug,axis_cyl(5,14,(x,190,203),(0,0,1)))
 housing=union(housing,lug)
# 供油及回油通道。供油沟开在箱座剖分面，盖内壁设引油槽。
for x,d,D,B,should,loc in bearings:
 r=D/2
 for face,sg in [(75,1),(355,-1)]:
  lo,hi=sorted([face,face+sg*35])
  housing=cut(housing,box(x+r+1,x+r+7,-3,0,lo,hi))
  # 端面连通供油沟与盖止口槽
  a,b=sorted([face,face+sg*2])
  housing=cut(housing,box(x+r-2,x+r+7,-2,2,a,b))
  # 轴承外侧回油，由端盖下槽接轴向回油孔
  housing=cut(housing,axis_cyl(2,hi-lo,(x+10,-r-4,lo),(0,0,1)))
  housing=cut(housing,box(x-2,x+12,-r-6,-r-2,a,b))
 # 内壁引油槽与剖分面供油沟相连
 housing=cut(housing,box(x+r+1,x+r+7,0,60,107,110.01))
 housing=cut(housing,box(x+r+1,x+r+7,0,60,319.99,323))
base=cqbase=cut(housing,box(-100,700,0,220,0,450))
cover=cut(housing,box(-100,700,-250,0,0,450))
print('箱体完成',flush=True)
parts={}
def add(name,s,kind):
 parts[name]=(s,kind)
add('01_输入齿轮轴',s1,'shaft');add('02_中间轴',s2,'shaft');add('03_输出轴',s3,'shaft')
add('04_高速大齿轮',g2,'gear');add('05_低速小齿轮',g3,'gear');add('06_低速大齿轮',g4,'gear')
add('07_箱座',base,'housing');add('08_箱盖',cover,'housing')
def stepped_ring(x,segs):
 s=None
 for lo,hi,ro,ri in segs:
  a=ring(ro,ri,lo,hi,x); s=a if s is None else union(s,a)
 return s
sleeves=[
 ('09_输入左隔套',80,[(50,86.5,21,16)]),('10_输入右隔套',80,[(343.5,350,21,17.5)]),
 ('11_中间左外隔套',240,[(79,84.5,22,17.5)]),
 ('12_中间左内隔套',240,[(105.5,115,22,17.5),(115,125,27,17.5)]),
 ('13_中间右内隔套',240,[(305,315,27,17.5),(315,324.5,22,17.5)]),
 ('14_中间右外隔套',240,[(345.5,351,22,17.5)]),
 ('15_输出左隔套',410,[(79,84,35,30)]),
 ('16_输出右内隔套',410,[(302.5,313,42.5,30),(313,324,35,30)]),
 ('17_输出右外密封套',410,[(346,351,35,30),(351,355,35,27.5),(355,400,30,27.5)])]
for name,x,segs in sleeves:add(name,stepped_ring(x,segs),'sleeve')
for i,(x,d,D,B,should,loc) in enumerate(bearings):
 for end,zc in [('A',95),('B',335)]:
  add(f'轴承_{["I","II","III"][i]}_{end}_{["6207","6307","6212"][i]}',ring(D/2,d/2,zc-B/2,zc+B/2,x),'bearing')
# 端盖，孔口及压盖止口以轴承位置为基准
for i,(x,od,pc,n,ang,sz,th,inner,pa,pb) in enumerate(capdata):
 D=bearings[i][2]
 for end,face,sg,dep in [('A',75,1,pa),('B',355,-1,pb)]:
  opened=(i==0 and end=='A') or (i==2 and end=='B')
  thick=12 if (i==0 and end=='A') else 14 if (i==2 and end=='B') else th
  lo,hi=sorted([face,face-sg*thick]); p0,p1=sorted([face,face+sg*dep])
  cap=union(cyl(od/2,lo,hi,x),cyl(D/2-0.1,p0,p1,x))
  cap=cut(cap,cyl(inner/2,p0-0.01,p1+0.01,x))
  if opened:
   sealOD=62 if i==0 else 80; throat=46 if i==0 else 64
   cap=cut(cap,cyl(throat/2,lo-0.01,hi+0.01,x))
   sl,sh=(lo-0.01,lo+8) if end=='A' else (hi-8,hi+0.01)
   cap=cut(cap,cyl(sealOD/2,sl,sh,x))
   add(f'油封_{"输入" if i==0 else "输出"}',ring(sealOD/2,(42 if i==0 else 60)/2,sl+0.01,sh-0.01,x),'seal')
  else:
   relief=[46,50,78][i]; depth=[6,6,8][i]
   rl,rh=(face-thick+3,face+depth) if end=='A' else (face-depth,face+thick-2)
   cap=cut(cap,cyl(relief/2,rl,rh,x))
  # 止口外圆四条轴向槽，止口端面开径向槽
  rr=D/2; ri=inner/2
  for sg2 in [-1,1]:
   aa,bb=sorted([sg2*(rr-2.1),sg2*(rr+0.1)])
   cap=cut(cap,box(x+aa,x+bb,-2,2,p0-0.01,p1+0.01))
   cap=cut(cap,box(x-2,x+2,aa,bb,p0-0.01,p1+0.01))
  a,b=sorted([face+sg*(dep-1),face+sg*(dep+0.01)])
  for sg2 in [-1,1]:
   aa,bb=sorted([sg2*ri,sg2*(rr+0.01)])
   cap=cut(cap,box(x+aa,x+bb,-2,2,a,b))
   cap=cut(cap,box(x-2,x+2,aa,bb,a,b))
  # 盖与箱体接触面的下回油槽
  a,b=sorted([face,face-sg*1])
  cap=cut(cap,box(x-2,x+2,-rr-6,-rr+3,a,b))
  for j in range(n):
   a=m.radians(ang+360*j/n);xx=x+pc/2*m.cos(a);yy=pc/2*m.sin(a)
   cap=cut(cap,cyl((sz+0.6 if sz==6 else 9)/2,lo-1,hi+1,xx,yy))
   # 简化螺钉，头部位于盖外
   headz=lo if end=='A' else hi
   screwlen=(25 if thick==12 else 20) if sz==6 else (25 if thick==14 else 20)
   shaftlo,shafthi=sorted([headz,headz+sg*screwlen])
   sh=cyl(sz/2,shaftlo,shafthi,xx,yy)
   h0,h1=(headz-4,headz) if end=='A' else (headz,headz+4)
   sh=union(sh,cyl(sz*0.85,h0,h1,xx,yy))
   add(f'端盖螺钉_{i+1}{end}_{j+1}',sh,'fastener')
  add(f'端盖_{i+1}{end}',cap,'cap')
# 联轴器仅用外形和配合孔表示，采购件的柱销等以厂家图为准
hub1=ring(35,16,-10,50,80);hub1=cut(hub1,box(75,85,0,19.3,-11,51))
hub3=ring(50,27.5,400,512,410);hub3=cut(hub3,box(402,418,0,31.8,399,513))
add('LT6_减速器侧轮毂示意',hub1,'hub');add('LT9_减速器侧轮毂示意',hub3,'hub')
# 端面压板与沉头螺钉
def endplate(name,x,face,sign,od,t,thread):
 lo,hi=sorted([face,face+sign*t])
 plate=cyl(od/2,lo,hi,x)
 r=thread/2; head=thread*1.05
 plate=cut(plate,cyl(r+0.4,lo-1,hi+1,x))
 # 沉头朝外
 outer=lo if sign<0 else hi
 if sign>0: cone=c.Solid.makeCone(head,r+0.4,(head-r-0.4),V(x,0,hi),V(0,0,-1))
 else: cone=c.Solid.makeCone(head,r+0.4,(head-r-0.4),V(x,0,lo),V(0,0,1))
 plate=cut(plate,cone)
 add(name,plate,'plate')
 # 沉头螺钉示意，头顶与压板外侧齐平
 h=head-r-0.4
 depth=14 if thread==8 else 17
 if sign>0:
  screw=c.Solid.makeCone(head-0.05,r-0.1,h,V(x,0,hi),V(0,0,-1))
  screw=union(screw,cyl((3.35 if thread==8 else 4.15),face-depth,hi-h,x))
 else:
  screw=c.Solid.makeCone(head-0.05,r-0.1,h,V(x,0,lo),V(0,0,1))
  screw=union(screw,cyl((3.35 if thread==8 else 4.15),lo+h,face+depth,x))
 add(name+'_沉头螺钉',screw,'fastener')
# face 是轴端，sign 指压板向外方向
endplate('输入轴端压板',80,-10,-1,40,6,8)
endplate('输入轴右压板',80,350,1,44,6,8)
endplate('中间轴左压板',240,79,-1,46,6,8)
endplate('中间轴右压板',240,351,1,46,6,8)
endplate('输出轴左压板',410,79,-1,74,8,10)
endplate('输出轴端压板',410,512,1,64,8,10)
# 对应平键
def keysolid(x,r,z0,z1,b,h,rounded):
 y0=r-{10:5,14:5.5,20:7.5,16:6}[b]; y1=y0+h
 if not rounded:return box(x-b/2,x+b/2,y0,y1,z0,z1)
 a=box(x-b/2,x+b/2,y0,y1,z0+b/2,z1-b/2)
 for z in [z0+b/2,z1-b/2]:a=union(a,axis_cyl(b/2,h,(x,y0,z),(0,1,0)))
 return a
for name,x,r,z0,z1,b,h,roundend in [
 ('输入平键',80,16,-8,48,10,8,True),('高速轮平键',240,22.5,128.5,173.5,14,9,True),
 ('低速小轮平键',240,22.5,210,300,14,9,True),('低速大轮平键',410,37.5,208.75,298.75,20,12,True),
 ('输出平键',410,27.5,402,512,16,10,False)]:
 add(name,keysolid(x,r,z0,z1,b,h,roundend),'key')
# 剖分面螺栓、螺母与垫圈
def hex_y(x,z,y0,y1,rad):
 return c.Workplane('XZ').polygon(6,2*rad).extrude(-(y1-y0)).val().translate((x,y0,z))
# 用明确的轴向圆柱构造，六角采用多边形面
def hexprism_y(x,z,y0,y1,r):
 pts=[(x+r*m.cos(m.pi*j/3),z+r*m.sin(m.pi*j/3)) for j in range(6)]
 # XZ 平面法向为 -Y
 return c.Workplane('XZ').polyline(pts).close().extrude(y1-y0).val().translate((0,y1,0))
for k,(x,z) in enumerate(bolts):
 sh=axis_cyl(5,35,(x,-25,z),(0,1,0));sh=union(sh,hexprism_y(x,z,10,17,9.24))
 add(f'箱体螺栓_{k+1:02}',sh,'fastener')
 nut=cut(hexprism_y(x,z,-18.4,-10,9.24),axis_cyl(5.05,14,(x,-24,z),(0,1,0)))
 add(f'箱体螺母_{k+1:02}',nut,'fastener')
 for side,y0,y1 in [('上',8,10),('下',-10,-8)]:
  w=cut(axis_cyl(10, y1-y0,(x,y0,z),(0,1,0)),axis_cyl(5.25,y1-y0+2,(x,y0-1,z),(0,1,0)))
  add(f'箱体垫圈_{k+1:02}{side}',w,'fastener')
for k,(x,z) in enumerate(pins):
 add(f'定位锥销_{k+1}',c.Solid.makeCone(4,4.16,16,V(x,-8,z),V(0,1,0)),'fastener')
# 视孔盖、垫片、通气器、油标和放油螺塞
gasket=cut(box(75,330,170,171,115,290),box(90,315,169,172,130,275))
vc=box(75,330,171,179,115,290)
for x in [82,323]:
 for z in [120,185,250,285]:
  gasket=cut(gasket,axis_cyl(3.3,3,(x,168,z),(0,1,0)))
  vc=cut(vc,axis_cyl(3.3,10,(x,170,z),(0,1,0)))
  sc=axis_cyl(3,16,(x,163,z),(0,1,0));sc=union(sc,axis_cyl(5,4,(x,179,z),(0,1,0)))
  add(f'视孔盖螺钉_{x}_{z}',sc,'fastener')
vc=cut(vc,axis_cyl(8,11,(300,169,260),(0,1,0)))
add('视孔盖',vc,'cover');add('视孔密封垫',gasket,'seal')
vent=axis_cyl(8,8,(300,171,260),(0,1,0));vent=union(vent,axis_cyl(14,12,(300,179,260),(0,1,0)))
add('通气器示意',vent,'fitting')
gauge=axis_cyl(10,10,(575,-124,210),(1,0,0))
gauge=union(gauge,axis_cyl(15,6,(585,-124,210),(1,0,0)))
add('油位观察件示意',gauge,'fitting')
plug=axis_cyl(7.95,20,(18,-172,295),(1,0,0))
plug=union(plug,axis_cyl(12,8,(10,-172,295),(1,0,0)))
add('放油螺塞示意',plug,'fitting')
print('检查与导出',len(parts),flush=True)
bad=[]
for name,(s,kind) in parts.items():
 if not s.isValid() or s.Volume()<=0 or len(s.Solids())!=1:bad.append(name)
print('无效实体',bad,flush=True)
if bad: raise RuntimeError('存在无效实体')
if not os.environ.get('SKIP_EXPORT'):
 for name,(s,kind) in parts.items():
  folder='STEP/标准件示意' if kind in ['bearing','seal','fastener','fitting','hub'] else 'STEP/零件'
  c.exporters.export(s,str(OUT/folder/(name+'.step')))
 colors={'shaft':(0.65,0.67,0.71),'gear':(0.75,0.68,0.42),'housing':(0.39,0.57,0.66),'cap':(0.47,0.63,0.69),'sleeve':(0.69,0.71,0.73),'bearing':(0.56,0.58,0.61),'fastener':(0.48,0.49,0.51),'seal':(0.22,0.23,0.24),'key':(0.8,0.73,0.5),'plate':(0.58,0.6,0.63),'cover':(0.47,0.63,0.69),'fitting':(0.5,0.5,0.5),'hub':(0.64,0.64,0.64)}
 assy=c.Assembly(name='Reducer')
 for name,(s,kind) in parts.items(): assy.add(s,name=name,color=c.Color(*colors[kind]))
 assy.save(str(OUT/'STEP/二级斜齿减速器_装配.step'))
# 绘图模块调用时保留实体
if os.environ.get('DRAW')=='1':
 import draw
 draw.generate(OUT,parts,base,cover,bolts,pins)
(OUT/'模型检查.json').write_text(json.dumps({'零件实例数':len(parts),'无效实体':bad,'中心距':[160,170],'说明':'标准件和螺纹为简化模型，尚需供应商尺寸和工艺复核'},ensure_ascii=False,indent=2))
print('完成',flush=True)
