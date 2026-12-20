import os
os.environ['SKIP_EXPORT']='1'
import build,draw
draw.generate(build.OUT,build.parts,build.base,build.cover,build.bolts,build.pins)
