"""用 FreeCAD 的 Python 运行，把 STEP 保存成可编辑的零件和装配文档。"""
import os,sys
from pathlib import Path
import FreeCAD as App
import Part
root=Path(__file__).resolve().parent
dest=root/'FreeCAD';dest.mkdir(exist_ok=True)
Gui=None
files=sorted((root/'STEP'/'零件').glob('*.step'))+sorted((root/'STEP'/'标准件示意').glob('*.step'))
doc=App.newDocument('Reducer')
groups={k:doc.addObject('App::DocumentObjectGroup',k) for k in ['MainParts','Purchased','Fasteners']}
for i,f in enumerate(files):
 sh=Part.read(str(f))
 ob=doc.addObject('Part::Feature','Part%03d'%i);ob.Label=f.stem;ob.Shape=sh
 group='MainParts' if f.parent.name=='零件' else 'Fasteners' if any(k in f.stem for k in ['螺','垫圈','定位销']) else 'Purchased'
 groups[group].addObject(ob)
 if Gui:
  ob.ViewObject.ShapeColor=(0.42,0.60,0.69) if '箱' in f.stem else (0.72,0.70,0.62) if '齿轮' in f.stem else (0.68,0.70,0.73)
 if f.parent.name=='零件' and f.stem[:2].isdigit() and int(f.stem[:2])<=8:
  one=App.newDocument('Single')
  obj=one.addObject('Part::Feature','Part');obj.Label=f.stem;obj.Shape=sh
  one.recompute();one.saveAs(str(dest/(f.stem+'.FCStd')));App.closeDocument(one.Name);App.setActiveDocument(doc.Name)
doc.recompute()
doc.saveAs(str(dest/'二级斜齿减速器_装配.FCStd'))
print('FreeCAD documents',len(files),flush=True)
