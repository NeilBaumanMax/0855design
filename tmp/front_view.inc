c.showPage()
c.setLineWidth(.35*mm)
c.rect(12*mm,12*mm,W-24*mm,H-24*mm)
for x in range(20,611,5): line_model(c,x-20,-10,x-20,535,HexColor('#dddddd'),.12)
for z in range(-10,536,5): line_model(c,0,z,590,z,HexColor('#dddddd'),.12)
txt(c,24,575,"主视图   /   箱体与齿轮定位辅助图     2 / 2",4.5)
# Tangent roof, circular end caps and a flat sump.
for left,right,r,base in [(30,570,160,460),(40,560,150,440)]:
    c.setLineWidth((.65 if r==160 else .4)*mm)
    c.arc(px(410-r),py(260+r),px(410+r),py(260-r),0,90)
    line_model(c,240,260-r,410,260-r,sw=.55)
    c.arc(px(240-r),py(260+r),px(240+r),py(260-r),90,90)
    # replace left half-circle with a raised tangent flank below it
    line_model(c,240-r,260,left,260,sw=.55)
    line_model(c,left,260,left,base,sw=.55)
    line_model(c,left,base,right,base,sw=.55)
    line_model(c,right,260,right,base,sw=.55)
line_model(c,18,260,584,260,sw=.26,dash=(9,2,1,2))
for x in (80,240,410):
    line_model(c,x,66,x,499,sw=.26,dash=(9,2,1,2))
for i,(x,z,da,b,name) in enumerate(gears):
    d=[52.459,267.541,72.407,267.593][i]
    for dia,col,dash in [(da,black,[]),(d,ink,[7*mm,2*mm,1*mm,2*mm])]:
        c.saveState()
        c.setStrokeColor(col)
        c.setLineWidth((.5 if not dash else .3)*mm)
        c.setDash(dash)
        c.circle(px(x),py(260),dia/2*mm)
        c.restoreState()
    label(x+10,274,name)
    if i==1: label(x-62,180,name)
dim(80,240,488,'a1 = 160')
dim(240,410,488,'a2 = 170')
width(570,360,200,583,'H = 200')
width(410,418.39825,43.2035,451,'43.20')
dim(30,570,516,'W = 540')
for x in (30,570): line_model(c,x,460,x,519,ink,.24)
c.rect(620*mm,25*mm,208*mm,545*mm)
for n,t in enumerate(["主视图   /   轴向观察","第六组    方案 2     A1    1:1    单位 mm","和第一页共用三条轴线。按同一横坐标上下对齐。","黑色实线为齿顶圆，蓝色点划线为分度圆。","中间轴两个齿轮同心，两级齿轮沿轴向错开。","齿轮          分度圆直径          齿顶圆直径","z1                 52.459                    57.459","z2               267.541                  272.541","z3                 72.407                    78.407","z4               267.593                  273.593","箱体高度试取值","中心高 H = 200，底厚 20，盖壁厚 10。","低速大齿轮齿顶圆半径为 136.7965。","油池底面净距 = 200 - 20 - 136.7965 = 43.20。","第二次讲解第 6 页给出 30 至 50 mm 的参考范围。","本图用于核对高度，箱盖外形及底厚待结构设计确定。","两页按实际大小打印，校验条应为 100 mm。"]):
    txt(c,628,550-17*n,t,5 if n in (0,5,10) else 3.5,ink if n in (0,5,10) else black)
line_model(c,610,500,710,500,sw=.7)
for x in [610,710]: line_model(c,x,498,x,502,sw=.7)
