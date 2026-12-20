from pathlib import Path
import ezdxf,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from ezdxf.addons.drawing import RenderContext,Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration,ColorPolicy,BackgroundPolicy
root=Path(__file__).resolve().parent
dest=root/'PDF图纸';dest.mkdir(exist_ok=True)
matplotlib.rcParams['savefig.bbox']=None
cfg=Configuration(color_policy=ColorPolicy.BLACK,background_policy=BackgroundPolicy.WHITE)
files=sorted((root/'CAD图纸').glob('*.dxf'))+sorted((root/'CAD图纸'/'补充零件图').glob('*.dxf'))
def size(p):
 if p.name.startswith('00_'):return 841,1189
 if p.name.startswith(('01_','02_','03_')):return 594,420
 if p.name.startswith(('04_','05_')):return 841,594
 if p.name.startswith('齿轮'):return 594,420
 if p.name.startswith(('视孔盖','视孔密封垫')):return 420,297
 return 297,210
with PdfPages(dest/'补充零件图合集.pdf') as allpdf:
 for i,p in enumerate(files):
  w,h=size(p);doc=ezdxf.readfile(p)
  fig=plt.figure(figsize=(w/25.4,h/25.4));ax=fig.add_axes([0,0,1,1])
  Frontend(RenderContext(doc),MatplotlibBackend(ax,adjust_figure=False),config=cfg).draw_layout(doc.modelspace(),finalize=True)
  ax.set_xlim(0,w);ax.set_ylim(0,h);ax.set_aspect('equal',adjustable='box');ax.axis('off')
  if i<6:fig.savefig(dest/(p.stem+'.pdf'),format='pdf')
  else:allpdf.savefig(fig)
  plt.close(fig)
  print(i+1,p.name,flush=True)
