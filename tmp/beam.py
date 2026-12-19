from math import *
from pathlib import Path
p=next(Path('mine').glob('03*/03*计算稿.md'))
s=p.read_text()
out=[]
diagrams=[]
life=[];fat=[]
q1,q2,q3,q4=[-d*f/2 for d,f in zip([52.459,267.541,72.407,267.593],[370.1,370.1,1302.7,1302.7])]
for i,(loads,T,n,C,C0,ax,fix,Y,e,model) in enumerate([
([(55,-1165.9,-445.2,q1)],30.58,1440,25.5,15.2,370.1,1,1.67126,.25931,6207),
([(55,1165.9,445.2,q2),(160,4095,-1564,q3)],148.25,282.353,33.2,19.2,932.6,0,1.59047,.27191,6307),
([(160,-4095,1564,q4)],520.82,76.401,47.8,32.8,1302.7,0,1.59937,.27013,6212)]):
 ratio=ax*.00125/C0
 for lo,hi,el,eh,yl,yh in [(.028,.056,.22,.26,1.99,1.71),(.056,.084,.26,.28,1.71,1.55)]:
  if lo<=ratio<=hi:
   f=(ratio-lo)/(hi-lo)
   e=el+f*(eh-el)
   Y=yl+f*(yh-yl)
 print(ratio,e,Y)
 name=['输入轴','中间轴','输出轴'][i]
 out.append(f'### 2.{i+1} {name}\n\n载荷 (u, Ft, Fr, q) 为 '+ '，'.join('(%g, %g, %g, %.2f)'%v for v in loads)+f'。设计扭矩 {T*1250:.1f} N·mm。')
 A=[];B=[]
 for j in [1,2]:
  m=sum(v[3] for v in loads) if j==2 else 0
  t=sum(v[j]*v[0] for v in loads)
  b=(m-t)/240
  a=-sum(v[j] for v in loads)-b
  out.append(f'{"切" if j==1 else "径"}向平面 B=({m:.2f}−({t:.2f}))/240={b:.2f}，A={-sum(v[j] for v in loads):.2f}−({b:.2f})={a:.2f}。')
  A.append(a);B.append(b)
 diagrams.append((loads,A,B,T))
 for k,R in enumerate([A,B]):
  r=hypot(*R)*.00125; f=ax*.00125 if k==fix else 0
  P=r if f/r<=e else .56*r+Y*f
  L=1e6/(60*n)*(C/P)**3
  life.append(f'|{name} {["A","B"][k]}|{model}|{n}|{C}/{C0}|{r:.5f}|{f:.5f}|{f/r:.3f}|{e}/{Y}|{P:.5f}|{L:,.0f}|')
  print(life[-1])
 out.append('|u 与截面|d|Mt|Mr|Md|Td|σ (MPa)|\n|---|---:|---:|---:|---:|---:|---:|')
 for u,d in [[(8.5,35),(27.5,42),(55,46.209),(82.5,42),(231.5,35)],[(10.5,35),(32,35),(55,45),(80,45),(110,45),(160,45),(208,35),(229.5,35)],[(11,60),(23,50),(95,50),(112.5,75),(160,75),(205.5,60),(229,60)]][i]:
  for side in (['左','右'] if u in [55,160] else ['']):
   mt,mr=[a*u for a in A]
   for h,t,r,q in loads:
    if h<u or h==u and side=='右':mt+=t*(u-h);mr+=r*(u-h)+q
   md=1.25*hypot(mt,mr);td=T*1250 if [u<=55,55<=u<=160,u>=160][i] else 0
   W=pi*d**3/32
   wt=2*W
   if d in [45,75] and u in [55,160]:
    bw,depth={45:(14,5.5),75:(20,7.5)}[d]
    delta=bw*depth*(d-depth)**2/(2*d)
    W-=delta
    wt-=delta
   print(round(W,2),round(wt,2),end=' ')
   row=f'|{u}{side}|{d}|{mt:.1f}|{mr:.1f}|{md:.1f}|{td:.1f}|{hypot(md,.6*td)/W:.2f}|'
   print(row);out[-1]+='\n'+row
   if i==2:
    a=md/W;b=td/(2*wt);ss=275*.94*.81/1.825/a;st=inf if b==0 else 140/(1.625/(.94*.76)+.1)/b
    fat.append(f'|{u}{side}|{d}|{a:.3f}|{b:.3f}|{ss:.2f}|{st:.2f}|{1/hypot(1/ss,1/st):.2f}|')
print(fat)
import json
Path("tmp/beam.json").write_text(json.dumps([out,diagrams,life,fat]))
