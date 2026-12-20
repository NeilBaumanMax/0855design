import os,time,json
os.environ['SKIP_EXPORT']='1'
import build as b
items=list(b.parts.items()); bounds={}
for n,(s,k) in items:
 q=s.BoundingBox();bounds[n]=[(q.xmin,q.xmax),(q.ymin,q.ymax),(q.zmin,q.zmax)]
out=[];total=0
for i,(n,(s,k)) in enumerate(items):
 for nn,(ss,kk) in items[i+1:]:
  if any(min(a[1],bb[1])-max(a[0],bb[0])<1e-5 for a,bb in zip(bounds[n],bounds[nn])):continue
  total+=1
  try:
   vol=s.intersect(ss).Volume()
   if vol>0.05:out.append([n,nn,round(vol,3)]);print('重叠',out[-1],flush=True)
  except Exception as e:out.append([n,nn,'检查失败 '+str(e)]);print('失败',n,nn,flush=True)
 print('检查',i+1,'/',len(items),flush=True) if i%20==0 else None
open(b.OUT/'全装配干涉检查.json','w').write(json.dumps({'候选对数':total,'重叠或失败':out,'阈值_mm3':0.05},ensure_ascii=False,indent=2))
print('总计',total,len(out),flush=True)
