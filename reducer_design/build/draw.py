"""生成可编辑 DXF。图纸采用毫米，几何由建模坐标和实际实体投影生成。"""
import math as m
import cadquery as c, ezdxf
from pathlib import Path
from OCP.HLRBRep import HLRBRep_Algo,HLRBRep_HLRToShape
from OCP.gp import gp_Ax2,gp_Pnt,gp_Dir
from OCP.HLRAlgo import HLRAlgo_Projector

def project(shape,normal,xd):
 a=HLRBRep_Algo(); a.Add(shape.wrapped)
 a.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0,0,0),gp_Dir(*normal),gp_Dir(*xd))))
 a.Update();a.Hide();h=HLRBRep_HLRToShape(a)
 result=[]
 for kind in ['VCompound','OutLineVCompound']:
  sh=getattr(h,kind)()
  if sh.IsNull():continue
  for e in c.Shape.cast(sh).Edges():
   typ=e.geomType()
   if typ=='LINE': pts=[e.startPoint(),e.endPoint()]
   else:
    pts=e.sample(80 if typ=='CIRCLE' and abs(e.Length()-2*m.pi*e.radius())<1e-4 else 28)[0]
   result.append([(p.x,p.y) for p in pts])
 return result

class Sheet:
 def __init__(self,w,h,title):
  self.w=w;self.h=h;self.doc=ezdxf.new('R2013',setup=True,units=4);self.ms=self.doc.modelspace()
  for n,col,ltype,lw in [('轮廓',7,'Continuous',35),('中心线',1,'CENTER2',18),('尺寸',3,'Continuous',18),('文字',7,'Continuous',18),('剖面',8,'Continuous',13),('细线',7,'Continuous',13)]:
   try:self.doc.layers.new(n,dxfattribs={'color':col,'linetype':ltype,'lineweight':lw})
   except Exception:self.doc.layers.new(n,dxfattribs={'color':col,'lineweight':lw})
  self.doc.styles.new('CJK',dxfattribs={'font':'NotoSansCJK-Regular.ttc'})
  self.rect(10,10,w-10,h-10,'轮廓');self.rect(20,20,w-20,h-20,'细线')
  self.txt(title,25,h-18,5)
 def line(self,a,b,layer='轮廓'):
  if m.dist(a,b)>1e-7:self.ms.add_line(a,b,dxfattribs={'layer':layer})
 def poly(self,pts,layer='轮廓',close=False):
  if len(pts)>1:self.ms.add_lwpolyline(pts,close=close,dxfattribs={'layer':layer})
 def rect(self,x0,y0,x1,y1,layer='轮廓'):
  self.poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],layer,True)
 def circle(self,p,r,layer='轮廓'):
  self.ms.add_circle(p,r,dxfattribs={'layer':layer})
 def txt(self,s,x,y,h=3.5,rot=0,layer='文字'):
  self.ms.add_text(str(s),dxfattribs={'height':h,'rotation':rot,'style':'CJK','layer':layer}).set_placement((x,y))
 def center(self,a,b):self.line(a,b,'中心线')
 def dim(self,a,b,base,vertical=False,label=None):
  if vertical:
   p=(base,a[1]);q=(base,b[1]); val=abs(b[1]-a[1])
  else:
   p=(a[0],base);q=(b[0],base); val=abs(b[0]-a[0])
  for u,v in [(a,p),(b,q)]:
   self.line(u,v,'尺寸')
  self.line(p,q,'尺寸')
  if vertical:
   for v,sg in [(p,1 if q[1]>p[1] else -1),(q,-1 if q[1]>p[1] else 1)]:
    self.poly([v,(v[0]-0.8,v[1]+sg*2.5),(v[0]+0.8,v[1]+sg*2.5)],'尺寸',True)
   self.txt(label or f'{val:g}',base-2,(p[1]+q[1])/2-3,3,90,'尺寸')
  else:
   for v,sg in [(p,1 if q[0]>p[0] else -1),(q,-1 if q[0]>p[0] else 1)]:
    self.poly([v,(v[0]+sg*2.5,v[1]-.8),(v[0]+sg*2.5,v[1]+.8)],'尺寸',True)
   t=label or f'{val:g}';self.txt(t,(p[0]+q[0])/2-len(t)*.85,base+1.2,3,0,'尺寸')
 def title(self,name,scale):
  self.rect(self.w-260,10,self.w-10,36)
  self.txt(name,self.w-255,24,4.5);self.txt('第六组   比例 '+scale+'   单位 mm',self.w-255,14,3)
 def save(self,path):self.doc.saveas(path)

def place(s,lines,origin,scale):
 for pts in lines:s.poly([(origin[0]+u*scale,origin[1]+v*scale) for u,v in pts])
def bounded(s,lines,lowerleft,minimum,scale):
 off=(lowerleft[0]-minimum[0]*scale,lowerleft[1]-minimum[1]*scale);place(s,lines,off,scale);return lambda u,v:(off[0]+u*scale,off[1]+v*scale)
def section(shape,axis,value):
 from build import box
 if axis=='z': slab=box(-100,700,-250,220,value-.02,value)
 else:slab=box(-100,700,-.02,0,0,550)
 return shape.intersect(slab)
def hatch_section(s,shape,axis,transform):
 for f in shape.Faces():
  p=f.Center();n=f.normalAt()
  if (axis=='z' and n.z<.99) or (axis=='y' and n.y<.99):continue
  def points(w):
   # 边端点保留尖角，曲线按弧长细分
   from OCP.BRepTools import BRepTools_WireExplorer
   from OCP.BRep import BRep_Tool
   ex=BRepTools_WireExplorer(w.wrapped); out=[]
   while ex.More():
    e=c.Edge(ex.Current()); typ=e.geomType()
    pts=[e.startPoint(),e.endPoint()] if typ=='LINE' else e.sample(32 if typ!='CIRCLE' else 96)[0]
    from OCP.BRep import BRep_Tool
    v=BRep_Tool.Pnt_s(ex.CurrentVertex())
    if pts[-1].sub(c.Vector(v.X(),v.Y(),v.Z())).Length < pts[0].sub(c.Vector(v.X(),v.Y(),v.Z())).Length: pts.reverse()
    out.extend(pts[:-1]);ex.Next()
   if len(out)<3:return []
   return [transform(p.x,p.y) if axis=='z' else transform(p.x,-p.z) for p in out]
  try:
   outer=points(f.outerWire());inners=[points(w) for w in f.innerWires()]
   if len(outer)<3:continue
   h=s.ms.add_hatch(dxfattribs={'layer':'剖面'});h.set_pattern_fill('ANSI31',scale=2.2,angle=0)
   h.paths.add_polyline_path(outer,is_closed=True,flags=1)
   for q in inners:
    if len(q)>2:h.paths.add_polyline_path(q,is_closed=True,flags=0)
  except Exception:pass

def rounded_rect(s,x0,x1,y0,y1,r):
 pts=[]
 for x,y,a in [(x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180),(x1-r,y0+r,270)]:
  for j in range(13):
   t=m.radians(a+90*j/12);pts.append((x+r*m.cos(t),y+r*m.sin(t)))
 s.poly(pts,'轮廓',True)

def shaft_sheet(out,name,segments,keys,gearinfo=None):
 s=Sheet(594,420,name+'  零件图'); s.title(name,'1:1')
 zmin=segments[0][0]; zmax=segments[-1][1]; xoff=55-zmin
 yc=263
 def X(z):return xoff+z
 for yy in [yc,143]:
  pts=[(X(segments[0][0]),yy-segments[0][2])]
  for lo,hi,r in segments:pts.extend([(X(lo),yy-r),(X(hi),yy-r)])
  for lo,hi,r in reversed(segments):pts.extend([(X(hi),yy+r),(X(lo),yy+r)])
  s.poly(pts,'轮廓',True)
 for lo,hi,r in segments:
  s.dim((X(lo),yc+r),(X(hi),yc+r),330,label=f'{hi-lo:g}')
  if hi-lo>=35:s.txt('Ø'+f'{2*r:g}',(X(lo)+X(hi))/2-5,yc-r-7,3.2)
 s.center((X(zmin)-8,yc),(X(zmax)+8,yc));s.center((X(zmin)-8,143),(X(zmax)+8,143))
 s.dim((X(zmin),yc+segments[0][2]),(X(zmax),yc+segments[-1][2]),389)
 if gearinfo:
  lo,hi,da,d,df=gearinfo
  for yy in [yc,143]:
   for r,lay in [(df/2,'细线'),(d/2,'中心线')]:
    s.line((X(lo),yy-r),(X(hi),yy-r),lay);s.line((X(lo),yy+r),(X(hi),yy+r),lay)
  s.txt('齿轮与轴一体，齿形参数见设计说明',X(hi)+5,205,3)
 for lo,hi,r,b,roundend in keys:
  if roundend:rounded_rect(s,X(lo),X(hi),143-b/2,143+b/2,b/2)
  else:s.rect(X(lo),143-b/2,X(hi),143+b/2)
  s.dim((X(lo),143-b/2),(X(hi),143-b/2),100 if lo==keys[0][0] else 91,label=f'{hi-lo:g}')
 s.txt('主视',25,304,3.5);s.txt('键槽方向视图',25,181,3.5)
 s.txt('轴段从左至右 Ø×长',25,81,3.5)
 vals=' / '.join(f'Ø{2*r:g}×{hi-lo:g}' for lo,hi,r in segments)
 s.txt(vals,25,70,3.3)
 s.txt('键槽 '+ '；'.join(f'Z={lo:g}…{hi:g}，宽{b:g}' for lo,hi,r,b,rd in keys),25,59,3.2)
 s.txt('两端轴向螺孔及配合见尺寸说明。肩根 R0.8，外端倒角 1×45°。',25,48,3.2)
 s.txt('材料 '+('40Cr 调质' if '输入' in name else '45 钢正火')+'；轴颈 Ra1.6。配合及键槽深度见说明。',25,38,3.2)
 s.save(out/(name+'.dxf'))

def housing_sheet(out,name,shape,half):
 s=Sheet(841,594,name+'  零件图');s.title(name,'1:2')
 normal=(0,1,0) if half=='base' else (0,-1,0)
 plan=project(shape,normal,(1,0,0))
 minv=(5,-355) if half=='base' else (5,75)
 p=bounded(s,plan,(40,330),minv,.5)
 s.txt('箱座上视' if half=='base' else '箱盖内侧视',40,488,4)
 s.dim(p(5,minv[1]),p(595,minv[1]),315,label='590')
 s.dim(p(595,minv[1]),p(595,minv[1]+280),350,True,label='280')
 # B 端向视图
 front=project(shape,(0,0,1),(1,0,0))
 ymin=-200 if half=='base' else 0
 q=bounded(s,front,(400,330),(5,ymin),.5)
 s.txt('B 端视图',400,548,4)
 s.dim(q(5,ymin),q(595,ymin),315,label='590')
 # 侧视
 side=project(shape,(-1,0,0),(0,0,1))
 r=bounded(s,side,(40,90),(75,ymin),.5)
 s.txt('侧视',40,300,4)
 # 剖面
 sec=section(shape,'z',95); lines=project(sec,(0,0,1),(1,0,0))
 t=bounded(s,lines,(235,90),(5,ymin),.5)
 hatch_section(s,sec,'z',t)
 s.txt('Z=95 座孔剖面',235,300,4)
 for x in [80,240,410]:
  a=t(x,0);s.center((a[0],a[1]-35),(a[0],a[1]+35))
 s.txt('轴线间距 160 / 170',235,76,3.2)
 s.txt('座孔及孔位详见尺寸说明',235,64,3.2)
 for j,line in enumerate([
 'HT200 尺寸与加工说明','剖分面为 Y=0','座孔中心 X=80 / 240 / 410',
 'A、B 面 Z=75 / 355','座孔 Ø72 / Ø80 / Ø110',
 '座孔 H7，合箱后同镗','壁厚 10，底厚 20',
 '内腔 X=40…560','内腔 Z=110…320',
 '内顶 Y=160，底 Y=−180','凸缘孔、销孔坐标见说明',
 '视孔与油口见说明','加工前去应力，清除毛刺']):s.txt(line,555,292-j*15,3.6 if j else 4.5)
 s.save(out/(name+'.dxf'))

def assembly_sheet(out,base,cover):
 s=Sheet(841,1189,'');s.txt('二级斜齿圆柱齿轮减速器  装配图',25,1171,5);s.title('二级斜齿减速器','1:1 / 局部 1:2')
 # 剖分平面处的箱座截面，Z 轴向下
 sec=section(base,'y',0)
 lines=project(sec,(0,1,0),(1,0,0))
 p=lambda x,v:(30+x,1120+v)
 place(s,lines,(30,1120),1);hatch_section(s,sec,'y',p)
 def pt(x,z):return (30+x,1120-z)
 def band(x,r,z0,z1,layer='轮廓'):
  a=pt(x-r,z1);b=pt(x+r,z0);s.rect(a[0],a[1],b[0],b[1],layer)
 def ann(x,ro,ri,lo,hi,layer='轮廓'):
  if ri==0:band(x,ro,lo,hi,layer);return
  for sg in [-1,1]:
   xa,xb=sorted([x+sg*ri,x+sg*ro]);u=pt(xa,hi);v=pt(xb,lo)
   s.rect(u[0],u[1],v[0],v[1],layer)
 segs=[(80,[(-10,86.5,16),(86.5,103.5,17.5),(103.5,122.5,21),(177.5,326.5,21),(326.5,350,17.5)]),
 (240,[(79,127,17.5),(127,175,22.5),(175,205,27),(205,303,22.5),(303,351,17.5)]),
 (410,[(79,106,30),(106,118,35),(118,190,25),(190,207.5,42.5),(207.5,300.5,37.5),(300.5,350,30),(350,512,27.5)])]
 for x,ss in segs:
  q=[pt(x-ss[0][2],ss[0][0])]
  for lo,hi,r in ss:q.extend([pt(x-r,lo),pt(x-r,hi)])
  for lo,hi,r in reversed(ss):q.extend([pt(x+r,hi),pt(x+r,lo)])
  s.poly(q,'轮廓',True);s.center(pt(x,-20),pt(x,525))
 for x,lo,hi,ra,rf,rp,hub,rim,web in [
  (80,122.5,177.5,28.7295,23.1045,26.2295,0,0,0),
  (240,125,175,136.2705,130.6455,133.7705,45,115,14),
  (240,205,305,39.2035,32.4535,36.2035,0,0,0),
  (410,207.5,302.5,136.7965,130.0465,133.7965,60,115,20)]:
  if web:
   mid=(lo+hi)/2
   for sg in [-1,1]:
    q=[(ra,lo),(ra,hi),(rim,hi),(rim,mid+web/2),(hub,mid+web/2),(hub,hi),(0,hi),(0,lo),(hub,lo),(hub,mid-web/2),(rim,mid-web/2),(rim,lo)]
    s.poly([pt(x+sg*r,z) for r,z in q],'轮廓',True)
  else:band(x,ra,lo,hi)
  for r,lay in [(rf,'细线'),(rp,'中心线')]:
   for xx in [x-r,x+r]:s.line(pt(xx,lo),pt(xx,hi),lay)
  s.txt('齿轮',*pt(x+ra+3,(lo+hi)/2),3)
 for x,d,D,B in [(80,35,72,17),(240,35,80,21),(410,60,110,22)]:
  for z in [95,335]:ann(x,D/2,d/2,z-B/2,z+B/2)
 for x,sp in [(80,[(50,86.5,21,16),(343.5,350,21,17.5)]),
 (240,[(79,84.5,22,17.5),(105.5,115,22,17.5),(115,125,27,17.5),(305,315,27,17.5),(315,324.5,22,17.5),(345.5,351,22,17.5)]),
 (410,[(79,84,35,30),(302.5,313,42.5,30),(313,324,35,30),(346,351,35,30),(351,355,35,27.5),(355,400,30,27.5)])]:
  for lo,hi,ro,ri in sp:ann(x,ro,ri,lo,hi,'细线')
 for x,D,od,inner,pa,pb,th in [(80,72,100,62,11,11.5,8),(240,80,110,70,9.5,9,8),(410,110,150,98,9,8.5,10)]:
  ann(x,D/2-.1,inner/2,75,75+pa);ann(x,D/2-.1,inner/2,355-pb,355)
  if x==80:
   ann(x,od/2,31,63,71);ann(x,od/2,23,71,75)
   ann(x,od/2,0,355,363)
  elif x==410:
   ann(x,od/2,0,65,75);ann(x,od/2,32,355,361);ann(x,od/2,40,361,369)
  else:
   ann(x,od/2,0,67,75);ann(x,od/2,0,355,363)
 for x,ro,ri,lo,hi in [(80,35,16,-10,50),(410,50,27.5,400,512),(80,20,0,-16,-10),(80,22,0,350,356),(240,23,0,73,79),(240,23,0,351,357),(410,37,0,71,79),(410,32,0,512,520)]:
  ann(x,ro,ri,lo,hi)
 s.txt('剖分面俯视  1:1',655,875,4)
 s.dim(pt(80,75),pt(240,75),1157,label='160')
 s.dim(pt(240,75),pt(410,75),1157,label='170')
 s.dim(pt(5,75),pt(595,75),1143,label='590')
 s.dim(pt(595,95),pt(595,335),640,True,label='240')
 # 横向剖面按实际箱体截面及齿轮常规画法
 for z,xx,gears in [(150,35,[(80,28.7295,26.2295,23.1045),(240,136.2705,133.7705,130.6455),(410,25,0,0)]),(255,350,[(80,21,0,0),(240,39.2035,36.2035,32.4535),(410,136.7965,133.7965,130.0465)])]:
  whole=base.fuse(cover).clean();sec=section(whole,'z',z);li=project(sec,(0,0,1),(1,0,0))
  tr=bounded(s,li,(xx,270),(5,-200),.5)
  hatch_section(s,sec,'z',tr)
  for x,ra,rp,rf in gears:
   cx,cy=tr(x,0);s.circle((cx,cy),ra*.5)
   if rp:
    s.circle((cx,cy),rp*.5,'中心线');s.circle((cx,cy),rf*.5,'细线')
   s.center((cx-8,cy),(cx+8,cy));s.center((cx,cy-8),(cx,cy+8))
  s.txt(f'Z={z} 横剖示意  1:2',xx,475,4)
 # 参数与明细
 for j,line in enumerate(['传动参数','高速级 20/102，mn=2.5','低速级 23/85，mn=3','压力角 20°，零变位','旋向 左/右/右/左','轴承 6207 / 6307 / 6212','输入 1440 r/min','输出 76.401 r/min','中心高 200','轴向齿宽中心 150 / 255','油面 Y=−124','详见完整尺寸说明']):s.txt(line,655,1125-j*18,3.7)
 def balloon(num,target,where):
  t=pt(*target);w=pt(*where)
  s.line(t,w,'细线');s.circle(w,4,'尺寸');s.txt(str(num),w[0]-len(str(num))*.95,w[1]-1.5,3,0,'尺寸')
 for num,target,where in [
  (1,(570,200),(605,205)),(3,(80,0),(53,20)),(4,(240,190),(285,188)),(5,(410,180),(455,183)),
  (6,(345,150),(368,119)),(7,(210,255),(182,265)),(8,(530,255),(550,283)),
  (9,(101,65),(123,60)),(10,(101,347),(125,363)),(11,(261,82),(285,73)),
  (12,(265,115),(290,106)),(13,(266,312),(290,315)),(14,(261,348),(288,365)),
  (15,(444,81),(468,71)),(16,(450,310),(476,321)),(17,(440,376),(465,392)),
  (18,(112,95),(137,86)),(19,(275,335),(302,344)),(20,(459,335),(486,348)),
  (21,(127,69),(150,60)),(22,(127,360),(151,374)),(23,(292,70),(316,57)),
  (24,(292,360),(320,377)),(25,(481,70),(507,57)),(26,(481,365),(510,382))]:
  balloon(num,target,where)
 # 箱盖标号指向左侧横剖外壳
 s.line((280,452),(312,462),'细线');s.circle((316,465),4,'尺寸');s.txt('2',315,463.5,3,0,'尺寸')
 # 安装孔定位俯视
 s.txt('地脚孔位置  1:4',35,582,4)
 for xx in [10,540]:
  s.rect(40+(xx-10)*.25,500,40+(xx+50-10)*.25,570,'细线')
 for xx in [35,565]:
  for zz in [90,340]:
   cx=40+(xx-10)*.25;cy=500+(zz-75)*.25
   s.circle((cx,cy),18*.25/2);s.center((cx-4,cy),(cx+4,cy));s.center((cx,cy-4),(cx,cy+4))
 s.dim((46.25,503.75),(178.75,503.75),490,label='530')
 s.dim((178.75,503.75),(178.75,566.25),195,True,label='250')
 s.txt('安装孔 4×Ø18，中心距 530×250。',220,560,4)
 s.txt('分箱面 Y=0；轴承定位端 I-B、II-A、III-A。',220,546,4)
 s.txt('齿轮及轴承采用常规画法，油路和配合见尺寸说明。',220,532,4)
 s.txt('明细表',35,239,5)
 names=[
 ('箱座',1),('箱盖',1),('输入齿轮轴',1),('中间轴',1),('输出轴',1),('高速大齿轮',1),('低速小齿轮',1),('低速大齿轮',1),
 ('输入左隔套',1),('输入右隔套',1),('中间左外隔套',1),('中间左内隔套',1),('中间右内隔套',1),('中间右外隔套',1),
 ('输出左隔套',1),('输出右内隔套',1),('输出右外密封套',1),('6207 轴承',2),('6307 轴承',2),('6212 轴承',2),
 ('端盖 1A',1),('端盖 1B',1),('端盖 2A',1),('端盖 2B',1),('端盖 3A',1),('端盖 3B',1),
 ('油封 42×62×8',1),('油封 60×80×8',1),('输入左压板',1),('输入右压板',1),('中间轴压板',2),('输出左压板',1),('输出右压板',1),
 ('A10×8×56 键',1),('A14×9×45 键',1),('A14×9×90 键',1),('A20×12×90 键',1),('B16×10×110 键',1),
 ('LT6 轮毂示意',1),('LT9 轮毂示意',1),('M10×35 螺栓',14),('M10 螺母',14),('M10 垫圈',28),('锥销 8×16',2),
 ('M6×25 端盖螺钉',4),('M6×20 端盖螺钉',12),('M8×20 端盖螺钉',6),('M8×25 端盖螺钉',6),
 ('M8×20 沉头螺钉',4),('M10×25 沉头螺钉',2),('视孔盖',1),('视孔密封垫',1),('通气器',1),('油位观察件',1),('放油螺塞',1),('M6×16 视孔盖螺钉',8)]
 for col in range(2):
  xx=35+col*310
  s.rect(xx,35,xx+295,234,'细线')
  s.txt('序号     名称                                        数量',xx+4,227,3.6)
  s.line((xx,223),(xx+295,223),'细线')
  for row,(name,qty) in enumerate(names[col*28:(col+1)*28]):
   yy=216-row*6.4
   s.txt(f'{col*28+row+1:02}',xx+5,yy,3.5);s.txt(name,xx+35,yy,3.5);s.txt(str(qty),xx+255,yy,3.5)
 for j,line in enumerate(['装配说明','座孔合箱后同镗。','按 A、B 端定位。','油封主唇朝箱内。','齿轮装配后检查转动。','端盖止口和油路对正。','采购件按厂家图复核。','未画电机及卷筒。']):
  s.txt(line,655,455-j*12,3.5)
 s.save(out/'00_减速器装配图.dxf')

def generate(out,parts,base,cover,bolts,pins):
 dest=Path(out)/'CAD图纸'
 shaft_sheet(dest,'01_输入轴',[(-10,86.5,16),(86.5,103.5,17.5),(103.5,122.5,21),(122.5,177.5,28.7295),(177.5,326.5,21),(326.5,350,17.5)],[(-8,48,16,10,True)],(122.5,177.5,57.459,52.459,46.209))
 shaft_sheet(dest,'02_中间轴',[(79,127,17.5),(127,175,22.5),(175,205,27),(205,303,22.5),(303,351,17.5)],[(128.5,173.5,22.5,14,True),(210,300,22.5,14,True)])
 shaft_sheet(dest,'03_输出轴',[(79,106,30),(106,118,35),(118,190,25),(190,207.5,42.5),(207.5,300.5,37.5),(300.5,350,30),(350,512,27.5)],[(208.75,298.75,37.5,20,True),(402,512,27.5,16,False)])
 housing_sheet(dest,'04_箱座',base,'base');housing_sheet(dest,'05_箱盖',cover,'cover')
 assembly_sheet(dest,base,cover)
