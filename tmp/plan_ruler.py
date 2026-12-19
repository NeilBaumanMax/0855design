exec(open('tmp/paper500.py').read().split('p=folder/')[0])
import pymupdf as fitz
for k,ratio,fn,tx,ty in [(.5,'1:2','1比2',34,29)]:
    p=folder/f'俯视图_500×350_{fn}.pdf'
    c=canvas.Canvas(str(p),pagesize=(500*mm,350*mm))
    c.setTitle('减速器装配草图   俯视图   '+ratio)
    c.saveState()
    for step,color,weight in [(1,'#d2e2e7',.08),(5,'#accbd3',.13),(10,'#94bbc4',.16),(50,'#53979c',.24)]:
        c.setStrokeColor(HexColor(color))
        c.setLineWidth(weight*mm)
        for v in range(12,377):
            if v%step==0: c.line(v*mm,11*mm,v*mm,339*mm)
        for v in range(12,339):
            if v%step==0: c.line(11*mm,v*mm,377*mm,v*mm)
    c.restoreState()
    draw(plan.replace('size=4.4','size=5'),tx,ty,k)
    c.setFillColor(white)
    c.rect(377*mm,7*mm,116*mm,336*mm,fill=1,stroke=0)
    c.line(377*mm,6*mm,377*mm,344*mm)
    def write(y,t,n=4,col=black):txt(c,385,y,t,n,col)
    write(326,'减速器装配草图',7,ink)
    write(313,'俯视图     /     比例  '+ratio+'     /     单位  mm',4.6)
    write(301,'第六组     两级斜齿圆柱齿轮减速器',4)
    for y in [292,205,120,50]:panel_line(c,384,y,102)
    write(280,'坐标纸定位    /    纸面距离',4.8,ink)
    write(269,'左上角为零点，边尺每格 5 cm，表内用 mm。')
    for i,(name,vals) in enumerate([('轴线距左边',[tx+(20+x)*k for x in [80,240,410]]),('支点距上边',[350-ty-(560-z)*k for z in [95,335]]),('齿宽中线距上边',[350-ty-(560-z)*k for z in [150,255]]),('箱体左右边距左边',[tx+(20+x)*k for x in [30,570]]),('箱体前后壁距上边',[350-ty-(560-z)*k for z in [100,330]])]):
        write(257-10*i,name+'     '+' / '.join('%g'%v for v in vals))
    write(193,'轴系与箱体    /    实际尺寸',4.8,ink)
    for i,t in enumerate(['轴         轴承          轴颈        座孔','I            6207            35            72','II           6307            35            80','III          6212            60           110','箱体主体    540 × 230      跨距    240','含座长    280        含端盖长    300']):write(181-10*i,t)
    write(108,'转画说明',4.8,ink)
    for i,t in enumerate([f'实长乘 {k} 作图，标注写实际尺寸。','蓝色点划线表示分度线。','绿色为端盖，橙色为油封。','浅棕色为套筒，斜线为箱壁。','输入和输出轴伸处各设一只透盖。']):write(97-10*i,t)
    write(38,'500 × 350 mm   横向    按实际大小打印')
    rule(385,18)
    c.setFillColor(white)
    for x,y,w,h in [(0,339,500,11),(0,0,500,11),(0,0,11,350),(489,0,11,350)]: c.rect(x*mm,y*mm,w*mm,h*mm,stroke=0,fill=1)
    c.setFillColor(HexColor('#0a6266'))
    c.setStrokeColor(HexColor('#0a6266'))
    c.setFont('Helvetica-Bold',4*mm)
    c.setLineWidth(.4*mm)
    for x in range(50,500,50):
        for y,sign in [(340,-1),(10,1)]:
            c.line(x*mm,y*mm,x*mm,(y+sign*4)*mm)
            c.drawCentredString(x*mm,(y+1.5 if sign<0 else y-3.7)*mm,str(x//10))
    for y in range(50,350,50):
        for x,sign in [(10,1),(490,-1)]:
            c.line((x+sign*1.5)*mm,y*mm,(x+sign*5)*mm,y*mm)
            c.drawCentredString((x-sign*2.6)*mm,(y-1.35)*mm,str((350-y)//10))
    for x,y,t in [(7,341,'0'),(493,341,'50'),(7,7,'35'),(493,7,'50')]:
        c.drawCentredString(x*mm,y*mm,t)
    c.setStrokeColor(HexColor('#233947'))
    c.setLineWidth(.45*mm)
    c.rect(11*mm,11*mm,478*mm,328*mm,stroke=1,fill=0)
    c.setLineWidth(.32*mm)
    c.line(377*mm,11*mm,377*mm,339*mm)
    c.save()
    d=fitz.open(p)
    d[0].get_pixmap(matrix=fitz.Matrix(.61,.61)).save('/tmp/only'+fn+'.png')
