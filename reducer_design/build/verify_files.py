from pathlib import Path
import ezdxf,json
root=Path(__file__).resolve().parent
results={}
for p in sorted((root/'CAD图纸').rglob('*.dxf')):
 d=ezdxf.readfile(p); a=d.audit()
 if a.errors or len(d.modelspace())==0:results[str(p.relative_to(root))]=[str(e) for e in a.errors]
print('DXF',len(list((root/'CAD图纸').rglob('*.dxf'))),'失败',len(results))
(root/'图纸检查.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
assert not results
