# A01 道路对位。1号门据 2024-09 广外新闻网 97353 号报道，2号门据 H02 右下。
# 风采园和贝岗门保留 J08、J09 及 2023 贝岗实景中的深色分节铁门。
def build_gates():
    global gate_wings,gate_paint
    gate_wings=[]
    gate_paint=[]
    from math import cos, sin, pi, radians,hypot,atan2
    from random import Random
    rng=Random(721)
    groupname='校区门户 · 次入口'
    brick=mat('门房 · 赭红面砖','#ab5140',.81,0,.24)
    rose=mat('门房 · 陶红饰面','#bf5d49',.78,0,.16)
    trim=mat('门房 · 象牙白挑檐','#f3efe6',.58,0,.1)
    plaster=mat('门房 · 灰白勒脚','#dddcd4',.72,0,.14)
    stone=mat('门房 · 浅灰铺地','#b8b6af',.91,0,.2)
    gold=mat('次门 · 铜字','#e8ba77',.39,.48,.1)
    steel=mat('次门 · 不锈钢','#bbc3c5',.27,.69,.04)
    iron=mat('次门 · 深灰铁艺','#394045',.42,.45,.06)
    pane=mat('门房 · 反光窗','#4e6b6d',.24,.36,.08)
    warm=mat('门房 · 粉红防滑砖','#c98978',.83,0,.18)
    amber=mat('门房 · 金黄导向砖','#e6bc7e',.83,0,.12)
    blue=mat('门牌 · 靛蓝铝板','#235688',.39,.23)
    mortar=mat('门房 · 深红砖缝','#753d32',.87)
    light='#fdfbf0'
    def frame(u,v,angle):
        a=radians(angle)
        ca,sa=cos(a),sin(a)
        def p(x,y,z=0):return (u+(x*ca-y*sa)/.552253,v+(x*sa+y*ca)/.54912,z)
        def B(x,y,z,w,d,h,c,da=0):box(*p(x,y,z),w/.552253,d/.54912,h,c,a+da)
        def R(p1,p2,r,c,n=6):beam(p(*p1),p(*p2),r/.55,c,n)
        def O(x,y,z,r,h,c,n=12):cyl(*p(x,y,z),r/.55,h,c,n)
        def F(points,c):face([p(*pp) for pp in points],c)
        def P(points,z,h,c):poly([p(*pp)[:2] for pp in points],z,h,c)
        def T(s,x,y,z,size,c,da=0,font='simhei',scale=1):
            ob=label(s,p(x,y,z),size,c,a+da,font=font,scale=scale)
            if home and size<.28:
                ob.data.extrude=.006
                ob.data.bevel_depth=.001
        return p,B,R,O,F,P,T

    # 从市政道路朝校园看，+X 向右、+Y 指向校外。位置与 road_layout 的
    # 接入段相切，门翼按同一框架生成，沿街铁栏由 perimeter 接到翼端。
    retreat=8.0
    a1=radians(-127.997)
    homes={
        1:(746.789+retreat*sin(a1)/.552253,2009.729-retreat*cos(a1)/.54912,-127.997,13),
        2:(822,2626,-86,19),
        3:(313.999,2927.529,25.216,13.6),
        4:(373.415,2434.528,131.362,13),
    }
    def end_gate(obj,number):
        u,v,ang,pxwidth=homes[number]
        obj['生活区门号']=number
        obj['路口中心 A01']=[float(u),float(v)]
        obj['横向角度']=float(ang)
        obj['接入路宽像素']=float(pxwidth)

    def resident_edge(pxwidth):
        return .5523*pxwidth/2+.24

    def marking(points,tone='白'):
        gate_paint.append(([p(*q)[:2] for q in points],tone))

    def stripe(x,y,w,d,tone='白'):
        marking([(x+u*w*.5,y+v*d*.5) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]],tone)

    def apron(side,inner,outer,y0,y1,z,finish,tip,curb=()):
        # 从门前高台缓降到原人行道。纵向收窄的两边也封口，避免薄片悬空。
        # 倾斜面不参与水平路面镶嵌。沿 road_layout 的弯道边界折回内缘。
        floor=[(side*inner,y0,z),(side*outer,y0,z),(side*tip,y1,-.03)]
        for y,offset in reversed(curb or [(y1,0)]):
            floor.append((side*(inner+offset),y,z-(z+.03)*(y-y0)/(y1-y0)))
        if side*(y1-y0)>0:floor.reverse()
        F(floor,finish)
        for i in range(len(floor)):
            a,b=floor[i-1],floor[i]
            if a[1]==b[1]==y0:continue
            F([b,a,(*a[:2],-.057),(*b[:2],-.057)],plaster)

    def tuft(x,y,z,wx,wy,h,colors,n=8):
        r0=[(x,y,z-.5*h)]*n
        for frac,rad in ((-.31,.79),(.037,1),(.324,.81),(.5,0)):
            shift=rng.uniform(-.15,.15)
            r1=[(x+wx*rad*cos(2*pi*j/n+shift)*rng.uniform(.89,1.1),y+wy*rad*sin(2*pi*j/n+shift)*rng.uniform(.89,1.1),z+h*frac) for j in range(n)]
            for j in range(n):
                q=[r0[j-1],r0[j],r1[j],r1[j-1]]
                if rad==0:q.pop()
                if frac==-.31:q.pop(0)
                F(q[::-1],rng.choice(colors))
            r0=r1

    def gate_garden(x):
        # 一号门外墙下的半圆花池。白色栅片、紫红外圈、黄绿内圈和簕杜鹃。
        border=[]
        for j in range(37):
            a=pi*j/36
            xx,yy=x+1.16*cos(a),2.063+1.13*sin(a)
            border.append((xx,yy))
            B(xx,yy,.049,.069,.025,.15,trim,a+pi/2)
            O(xx,yy,.196,.024,.014,trim,6)
            if j:
                for z in (.079,.154):R((*border[j-1],z),(xx,yy,z),.011,trim)
        P(border,.045,.108,'#665138')
        for r,n,colors,height in ((.96,24,['#713545','#893d4b','#5f2d37'],.26),
                                  (.68,17,['#9da745','#8ba040','#abb354'],.35)):
            for j in range(n):
                a=pi*(j+.5)/n
                tuft(x+r*cos(a),2.128+r*sin(a),.15+.5*height,.147,.139,height,colors,6)
        green=['#416631','#345728','#657c42']
        for dx in [-.18,0,.18]:
            tuft(x+dx,2.42,.626,.27,.265,.95-abs(dx),green)
        for j in range(15):
            a=2*pi*j/15
            z=rng.uniform(.68,1.13)
            dx,dy=.34*cos(a),.248*sin(a)
            tuft(x+dx,2.42+dy,z,.146,.114,.29,green,6)
            tuft(x+1.26*dx,2.42+1.27*dy,z+.073,.077,.081,.136,['#ed6792','#cd3566','#b33d74'],5)

    for idx,(name,u,v,ang,pxwidth,side) in enumerate([
            ('教学区西门',740,1894,51,16,-1),('生活区1号门',*homes[1],1),
            ('生活区2号门',*homes[2],1),('教学区东南门',1383,2026,-40,18,1)]):
        begin(groupname,name+' · 双岗亭与通廊')
        p,B,R,O,F,P,T=frame(u,v,ang)
        home=idx in (1,2)
        edge=resident_edge(pxwidth) if home else .55*pxwidth/2
        east=idx==3
        finish=rose if east else brick
        sign='教学区东门' if east else name
        passage=4.25 if idx==0 else 3.55
        def window(cx,cy,width,axis,normal,pieces):
            # Box sections are oriented through a local façade frame.
            def W(t,s,z,w,d,h,c):
                B(cx+t if axis==0 else cx+s*normal,cy+s*normal if axis==0 else cy+t,z,
                  w if axis==0 else d,d if axis==0 else w,h,c)
            W(0,.055,1.08,width+.07,.12,1.28,trim)
            W(0,.125,1.145,width-.08,.035,1.145,pane)
            W(0,.1,1.025,width+.19,.24,.065,plaster)
            for k in range(pieces+1):W(-width/2+.04+(width-.08)*k/pieces,.151,1.137,.046,.034,1.167,trim)
            W(0,.153,2.104,width-.04,.032,.033,trim)
        for s in (-1,1):
            main=s==side
            extra=passage if main else 0
            w=3.55 if main else 3.95
            x=s*(edge+extra+w/2)
            roofx=x-s*extra/2
            roofw=w+extra
            B(roofx,0,-.058,roofw+.4 if home else roofw+.56,5.15,.18,stone)
            B(x,0,.115,w+.09,4.04,.76,plaster)
            B(x,0,.83,w+.15,4.12,.085,trim)
            B(x,0,.915,w,3.98,2.345,finish)
            # Front masonry and the two return walls.
            for i in range(1,5 if east else 24):
                zz=.92+i*(.45 if east else .095)
                joint=mortar if home else '#914338'
                B(x,1.993,zz,w,.012,.013 if east else .007,joint)
                B(x-s*w/2,0,zz,.014,3.965,.011 if east else .007,joint)
                if home:
                    # 清水砖交错竖缝。省略窗框和玻璃背后的细线。
                    B(x,-1.993,zz,w,.012,.007,joint)
                    for k in range(15):
                        dx=(k-7+.5*(i%2))*.251
                        if abs(dx)>w/2-.018:continue
                        for front in (-1,1):
                            if 1.03<zz<2.4 and abs(dx)<1.06 and (main or front<0 or idx==2):continue
                            B(x+dx,1.991*front,zz-.088,.007,.011,.086,joint)
            if east:
                for i in range(1,5):B(x-w/2+w*i/5,1.995,.94,.012,.011,2.23,'#964637')
            if main:
                window(x,1.99,2.2,0,1,3)
                T(sign,x,2.037,2.67,.29,gold)
            elif idx==2:
                window(x,1.99,2.29,0,1,3)
                T('广东外语外贸大学',x,2.043,2.68,.31,gold,font='simkai')
            else:
                signmetal=steel if idx==1 else gold
                T('广东外语外贸大学',x,2.038 if home else 2.048,2.19,.39,signmetal,font='simkai',scale=.98)
                T('GUANGDONG UNIVERSITY OF FOREIGN STUDIES',x,2.017 if idx==1 else 2.049,1.78,.145,signmetal,scale=1.01)
            window(x,-1.99,2.05,0,-1,3)
            window(x-s*w/2,.82,1.45,1,-s,2)
            B(x-s*(w/2+.06),-.92,.13,.126,1.03,2.29,trim)
            B(x-s*(w/2+.135),-.92,.17,.041,.87,2.17,'#d1d0c2')
            B(x-s*(w/2+.16),-.92,1.12,.024,.73,1.105,pane)
            B(x-s*(w/2+.19),-.58,.99,.059,.036,.24,steel)
            # The lower cornice bridges the walkway but leaves the vehicle lanes open.
            B(roofx,0,3.14,roofw+.05,4.05,.174,finish)
            B(roofx,0,3.278,roofw+.67,4.61,.13,trim)
            B(roofx,0,3.408,roofw+.84,4.78,.129,trim)
            B(roofx,0,3.537,roofw+.78,4.72,.062,plaster)
            B(roofx,0,3.6,roofw+.61,4.55,.038,'#bab2a7')
            if not east and not (main and idx==2):
                B(x,0,3.625,w-.16,3.79,.338,'#8f3d34')
                B(x,0,3.962,w+.32,4.24,.11,trim)
                B(x,0,4.072,w+.46,4.38,.077,trim)
                B(x,0,4.15,w+.31,4.23,.03,'#aea69c')
            else:B(roofx,0,3.637,roofw+.8,4.7,.07,trim)
            if main:
                B(s*(edge+extra/2),0,.124,extra-.19,5.1,.015,warm if home else '#c6beb5')
                for yy in (-1.73,1.73):
                    post=s*(edge+.31)
                    B(post,yy,.12,.663,.651,.838,plaster)
                    B(post,yy,.941,.689,.68,.09,trim)
                    B(post,yy,1.032,.545,.553,2.132,finish)
                    if idx==2:
                        for j in range(-1,2):
                            B(post+j*.17,yy,1.032,.132,.595,2.1,trim)
                    elif idx==1:
                        for j in range(1,21):B(post,yy,1.032+.095*j,.549,.559,.009,mortar)
                    else:B(post,yy,1.032,.143,.575,2.1,trim)
                    B(post,yy,3.112,.625,.65,.119,trim)
                    B(post,yy+.33,2.83,.267,.19,.242,iron)
                    B(post,yy+.435,2.87,.212,.022,.16,light)
                    B(s*(edge+extra/2),yy*.73,3.133,extra-.77,.12,.055,light)
                    rz=3.71 if east else 3.637
                    R((s*(edge+.12),yy,rz+.29),(s*(edge+extra-.1),yy,rz+.29),.021,steel)
                    for j in range(6):O(s*(edge+.14+(extra-.25)*j/5),yy,rz,.017,.31,steel,6)
                # Access control pedestals, card readers and retractable fins.
                spaces=4 if idx==0 else 3
                if home:spaces=2
                step=(extra-.92)/spaces
                for j in range(spaces+1):
                    xx=s*(edge+.71+j*step)
                    B(xx,0,.141,.206,1.32,.91,steel)
                    B(xx,0,1.05,.221,1.34,.073,iron)
                    B(xx,.48,1.126,.17,.202,.018,'#4492a7')
                    B(xx,.662,.57,.157,.024,.402,'#356995')
                    B(xx,.679,.763,.07,.01,.042,'#8bff96')
                    if j<spaces:
                        if home:
                            # 玻璃翼片处于收拢状态，两通道均保留完整人行口。
                            B(xx+s*.115,-.053,.28,.026,.728,.679,'#70a4b1')
                        else:B(xx+s*.254,0,.28,.305,.054,.679,'#70a4b1')
                        R((xx,.25,1.12),(xx,.25,1.402),.022,steel)
                        B(xx,.25,1.4,.18,.07,.22,iron)
                        B(xx,.29,1.43,.145,.019,.169,pane)
            # 外侧短翼与沿街栅栏在 perimeter.py 共用立杆和花饰，保留门廊通行宽度。
            xx=s*(edge+extra+w)
            gate_wings.append((idx,p(xx+s*.167,0)[:2],p(xx+s*(1.5 if home else 3.4),0)[:2]))

        if home:end_gate(flush(),idx)
        begin(groupname,name+' · 车闸及人行道')
        # Flush flared threshold and paving for the reader queues.
        for s in (-1,1):
            out=edge+(passage+3.55 if s==side else 3.95)
            if home:
                front=3.0 if idx==2 and s<0 else 4.0
                P([(s*(edge-.25),-4),(s*(out-.34),-4),(s*(out+.2),-2.64),
                   (s*(out+.2),2.66),(s*(out-.18),front),(s*(edge-.25),front)],-.056,.106,warm)
                # 收边和出入口触感砖带。满足 road_surfaces 顶面镶嵌规则。
                B(s*(edge-.165),(front-4)/2,.022,.17,front+4,.04,plaster)
                if s==side:
                    for sign_y in (-1,1):
                        B(s*(edge+1.37),sign_y*3.28,.043,.36,1.44,.016,amber)
                        B(s*(edge+1.37),sign_y*2.885,.05,1.1,.28,.01,amber)
            else:
                P([(s*edge,-4.6),(s*(out-.55),-4.6),(s*(out+.19),-2.41),
                   (s*(out+.19),3.09),(s*(out-.18),4.65),(s*edge,4.65)],-.056,.089,stone)
        if idx==0:
            P([(-edge,-2.6),(edge,-2.6),(edge,1.96),(7.19,4.84),(7.19,8.42),
               (-7.19,8.42),(-7.19,4.84),(-edge,1.96)],-.041,.08,'#656365')
        if idx in (0,3):
            P([(-.38,-1.73),(.38,-1.73),(.38,1.55),(.25,1.82),(-.25,1.82),(-.38,1.55)],.018,.18,stone)
            B(0,.18,.197,.49,.78,1.29,'#9b9d94')
            B(0,.18,1.484,.54,.846,.068,steel)
            B(0,.58,.975,.31,.033,.342,iron)
            for s in (-1,1):
                length=edge-.427
                xx=s*(.274+length/2)
                B(xx,.02,1.086,length,.091,.089,trim)
                B(xx,.02,.266,length,.052,.054,steel)
                for i in range(12):
                    xp=s*(.274+length*(i+.5)/12)
                    B(xp,.02,.31,.034,.045,.774,steel)
                    B(xp,.02,1.08,.49*length/12,.1,.104,'#d5362e' if not east else '#eaba40')
                O(s*(edge-.109),.02,.014,.061,1.118,iron)
        else:
            # 双向伸缩闸，机头和叉架退到路边，保留直通路面。
            clear=2.6 if idx==1 else 3.7
            for s in (-1,1):
                length=edge-clear-.35
                high=1.44 if idx==1 else 1.82
                lead=s*(clear+.148)
                B(lead,0,.138,.293,.432,high-.1,steel)
                B(lead,.221,.501,.234,.03,high-.592,iron)
                B(lead,.243,high-.195,.196,.021,.027,'#ce4e36')
                B(lead,0,high+.038,.287,.421,.053,iron)
                for k in (-1,1):
                    R((lead,k*.095,.072),(lead,k*.207,.072),.086,iron,12)
                count=7 if idx==1 else 9
                for j in range(count+1):
                    xp=s*(edge-length*j/count)
                    for k in (-1,1):
                        O(xp,k*.185,.077,.022,high-.13,steel,8)
                        if j%2==0:R((xp,k*.122,.061),(xp,k*.195,.061),.075,iron,10)
                    R((xp,-.19,high-.067),(xp,.19,high-.067),.026,steel)
                    if j<count:
                        for h in (0.,.47):
                            for f in (-1,1):
                                R((xp,.202*f,.47+h+.283*f),
                                  (xp-s*length/count,.202*f,.47+h-.283*f),.015,steel)
                # 门内道闸竖起，向两侧分开，避免在通道中央设置装饰构件。
                x=s*(edge-.465)
                B(x,-1.169,-.035,.314,.422,1.093,steel)
                B(x,-1.169,1.058,.316,.426,.064,iron)
                B(x,-.954,.72,.227,.019,.187,iron)
                B(x,-.941,.811,.184,.012,.026,'#82d799')
                for j in range(8):
                    B(x,-.877,.906+.335*j,.087,.071,.335,'#bf352d' if j%2 else trim)
            if idx==1:
                # K02：门和中环东路之间有一条横过入口车道的人行横道。
                # 横道留在原街口；两侧补齐退距带内的缓坡和防滑砖，接回人行道。
                for j in range(-5,6):stripe(j*.632,3.502+retreat,.316,2.197)
                for s in (-1,1):
                    tip=edge+(3.2 if s==1 else 2.13)
                    P([(s*(edge-.25),4),(s*(tip+.45),4),(s*tip,retreat+.65),
                       (s*(edge-.25),retreat+.65)],-.054,.104,warm)
                    B(s*(edge-.165),(retreat+4.65)/2,.022,.17,retreat-3.35,.04,plaster)
                    apron(s,edge-.224,tip,retreat+.65,retreat+3.48,.05,warm,edge+1.81,
                          [(retreat+2.32,0),(retreat+3.48,.295 if s<0 else .17)])
                for j in range(8):
                    B(edge+1.37,4.27+j*.538,.05,.356,.521,.006,amber)
                    for k in range(-2,3):
                        B(edge+1.37+k*.061,4.27+j*.538,.056,.023,.456,.004,amber)
                gate_garden(-edge-1.975)
                # K03 从校内向外看的右侧为升高的独立薄檐和高柱。
                B(-edge-1.975,-.734,4.179,4.94,6.47,.106,trim)
                B(-edge-1.975,-.734,4.284,4.78,6.34,.061,'#c6c5bc')
                for xx in (-edge-.343,-edge-3.38):
                    B(xx,-3.273,.045,.554,.551,.628,plaster)
                    B(xx,-3.273,.673,.574,.564,.058,trim)
                    B(xx,-3.273,.731,.49,.476,2.699,brick)
                    B(xx,-3.273,3.43,.527,.503,.062,trim)
                    B(xx,-3.273,3.492,.453,.44,.687,trim)
                    for j in range(1,29):
                        B(xx,-3.513,.731+j*.095,.49,.011,.007,mortar)
                B(-edge-1.975,-3.273,4.127,1.611,.089,.052,light)
            else:
                # H02 门前人行岛旁黄网格，与路面一并镶嵌。
                lo,hi=1.45,4.22
                width=edge-.58
                for row in (lo,hi):
                    stripe(0,row,2*width,.102,'黄')
                for side_mark in (-1,1):
                    stripe(width*side_mark,(lo+hi)/2,.098,hi-lo,'黄')
                    for k in range(-5,6):
                        x0=k*1.62
                        y1=max(0,-width-x0)
                        y2=min(hi-lo,width-x0)
                        if y2-y1<.06:continue
                        marking([(side_mark*(x0+j+d),lo+j) for j,d in
                            [(y1,-.054),(y1,.054),(y2,.054),(y2,-.054)]],'黄')
        for s in (-1,1):
            for r in ((2.85,3.516) if home else (2.93,4.31)):
                x=s*(edge+.32)
                O(x,r,-.071 if home else -.02,.089,.909 if home else .858,iron)
                O(x,r,.658,.091,.076,'#f4cd66')
                O(x,r,.839,.091,.031,steel)
        if home:
            end_gate(flush(),idx)
        if idx==0:
            for k in range(-8,9):
                x=k*.81
                P([(x-.21,5),(x+.21,5),(x+.21,7.72),(x-.21,7.72)],.041,0,light)
                P([(x+.21,5),(x+.34,5.25),(x+.34,8.14),(x+.21,7.72)],.042,0,'#91c6d8')
        if east:
            for k in range(-5,6):
                x=k*1.24
                B(x,4.65,.02,.31,.49,.23,stone)
                B(x,4.65,.234,.33,.51,.068,iron)
                B(x,4.65,.297,.319,.499,.078,'#f6cf50')

    # 风采园门和贝岗门采用 J08、J09 中的尖顶灰铁扇。2023 年实拍中贝岗门
    # 靠左一扇向内折起，补入门侧的蓝色值班亭和沿街红白分隔桩。
    charcoal=mat('门扇 · 枪灰色烤漆','#454b52',.45,.46,.04)
    yellowblack=mat('限车墩 · 警示黄','#dfad42',.67)
    signal=mat('门前护桩 · 反光红','#c43e33',.48,.14)

    def pillar(x):
        B(x,0,-.046,.258,.29,.183,stone)
        B(x,0,.137,.207,.239,.018,iron)
        for j in (-1,1):
            for k in (-1,1):O(x+j*.084,k*.096,.155,.011,.017,steel,6)
        B(x,0,.137,.139,.155,2.276,charcoal)
        B(x,0,2.413,.157,.176,.048,iron)
        B(x,0,2.461,.131,.15,.014,charcoal)
        for z in (.33,1.883):
            B(x,0,z,.165,.177,.083,iron)
            for shift in (-.052,.052):
                R((x+shift,.088,z+.041),(x+shift,.101,z+.041),.012,steel)

    def leaf_panel(start,finish,hinged=False):
        # 横梃、交错装饰短档、两端管、合页和底部脚轮一并沿门扇旋转。
        ax,ay=start
        bx,by=finish
        a=atan2(by-ay,bx-ax)
        length=hypot(bx-ax,by-ay)
        def pt(d,off=0):
            return ax+d*cos(a)-off*sin(a),ay+d*sin(a)+off*cos(a)
        for z in (.144,2.196):
            B(*pt(length/2),z,length,.068,.078,charcoal,a)
        for d in (.03,length-.03):
            B(*pt(d),.175,.056,.068,2.075,charcoal,a)
        n=max(3,round((length-.06)/.161))
        gap=(length-.06)/n
        for k in range(1,n):
            d=.03+k*gap
            x,y=pt(d)
            B(x,y,.211,.033,.042,2.088,charcoal,a)
            B(x,y,2.29,.049,.05,.032,iron,a)
            corners=[xyz(*p(*pt(d+u*.035,v*.027),2.321)) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
            emit(corners+[xyz(*p(x,y,2.435))],[(0,1,2,3),(1,0,4),(2,1,4),(3,2,4),(0,3,4)],iron)
            if k<n-1:
                B(*pt(d+gap/2),1.696 if k%2 else 1.93,gap-.02,.033,.03,charcoal,a)
        if hinged:
            for z in (.336,1.896):
                for h in (0,.085):O(*pt(0),z+h,.034,.075,steel,12)
                O(*pt(0),z+.075,.023,.01,iron)
                B(*pt(.096,.043),z+.062,.18,.018,.05,iron,a)
                for d in (.075,.158):
                    R((*pt(d,.05),z+.087),(*pt(d,.061),z+.087),.009,steel)
            d=length-.2
            R((*pt(d,-.043),.065),(*pt(d,.043),.065),.08,iron,10)
            B(*pt(d),.101,.112,.11,.055,steel,a)
            for f in (-1,1):
                B(*pt(d,.049*f),.061,.051,.01,.065,steel,a)
                R((*pt(d,.053*f),.065),(*pt(d,.064*f),.065),.015,iron)
            R((*pt(length-.12,.072),.87),(*pt(length-.12,.072),1.16),.016,steel)
            for z in (.87,1.16):
                R((*pt(length-.12,0),z),(*pt(length-.12,.072),z),.015,steel)

    def watch_box(x,y):
        cobalt=mat('门亭 · 蓝色喷涂夹芯板','#285b96',.45,.22)
        B(x,y,.044,2.176,2.17,.161,stone)
        B(x,y,.205,2.05,2.04,2.465,cobalt)
        for s in (-1,1):
            for t in (-1,1):O(x+s*1.013,y+t*1.01,.204,.061,2.491,steel)
            for axis in (0,1):
                def slot(d,r,z,w,b,h,col):
                    if axis==1:B(x+s*r,y+d,z,b,w,h,col)
                    else:B(x+d,y+s*r,z,w,b,h,col)
                slot(0,1.027,.227,2.021,.027,.07,steel)
                slot(0,1.026,2.542,2.019,.028,.029,trim)
                if axis==0 and s==-1:
                    # 校内侧独立门扇，铝合金包边、通风百叶、把手和下踏步。
                    slot(.11,1.047,.205,1.008,.078,2.215,trim)
                    slot(.11,1.095,.232,.929,.032,2.142,cobalt)
                    slot(.11,1.121,1.098,.802,.026,1.159,steel)
                    slot(.11,1.143,1.135,.73,.022,1.089,pane)
                    for k in range(8):slot(.11,1.126,.399+k*.045,.646,.034,.024,iron)
                    for h in (.902,1.056):slot(-.216,1.149,h,.023,.09,.022,steel)
                    slot(-.216,1.197,.9,.022,.025,.179,steel)
                    slot(.11,1.29,.043,1.088,.408,.083,plaster)
                    continue
                for j in range(-8,9):
                    slot(j*.107,1.023,.297,.009,.018,.745,blue)
                slot(0,1.049,1.048,1.923,.063,1.211,steel)
                for i in (-1,1):
                    slot(.461*i,1.087,1.123,.87,.022,1.064,pane)
                    slot(.071*i,1.11,1.523,.021,.025,.133,iron)
                    slot(.022*i,1.106,1.115,.026,.018,1.075,trim)
                    slot(.916*i,1.093,1.101,.031,.038,1.11,trim)
                slot(0,1.093,2.226,1.932,.096,.043,trim)
                slot(0,1.089,1.062,1.914,.11,.036,trim)
        B(x,y,2.653,2.233,2.223,.022,iron)
        B(x,y,2.671,2.248,2.234,.105,steel)
        B(x,y,2.776,2.17,2.159,.034,plaster)
        O(x-.58,y+.809,2.811,.089,.038,iron)
        O(x-.58,y+.809,2.848,.065,.12,signal)
        O(x-.58,y+.809,2.968,.066,.011,steel)
        B(x,y+1.034,2.321,.612,.022,.168,blue)
        T('值  班  室',x,y+1.056,2.405,.119,trim)

    def motor_block(x,y):
        # 旧照中入口外侧的梯形黑黄墩，上下段共用相同的收分。
        for z,h,c in ((-.015,.172,iron),(.157,.135,yellowblack),(.292,.094,iron)):
            pts=[xyz(*p(x+u*(.235-.165*sz),y+v*(.236-.172*sz),sz))
                 for sz in (z,z+h) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
            emit(pts,cube,c)

    def pedestrian_sign(x,y):
        # K11 靠近蓝亭的过街标识，以三角形、行人和过街线做立体图案。
        O(x,y,.04,.041,2.77,steel)
        B(x,y+.062,2.284,.657,.064,.67,blue)
        F([(x-.293,y+.096,2.36),(x+.293,y+.096,2.36),(x,y+.096,2.873)],light)
        for j in range(-3,4):
            B(x+.069*j,y+.104,2.371,.048,.012,.029,iron,-.11)
        R((x+.033,y+.103,2.702),(x+.033,y+.119,2.702),.039,iron,12)
        for path in [[(.03,.656),(-.024,.545),(.093,.419)],
                     [(-.01,.553),(-.084,.485),(-.18,.468)],
                     [(.108,.543),(.072,.611),(.007,.636),(-.074,.575),(-.136,.575)]]:
            for (a,b),(c,d) in zip(path,path[1:]):
                R((x+a,y+.112,b+2),(x+c,y+.112,d+2),.017,iron)

    def entry_lane(side,edge,reach):
        # 两根承门柱之间留 2.32 米。风采园布置全高转闸，贝岗门保留双机箱摆闸。
        lane=side*(edge+1.16)
        kerb=mat('闸口 · 烧面芝麻灰','#909392',.86,0,.17)
        joint=mat('闸口 · 分隔缝','#797a76',.84)
        sand=mat('闸口 · 防滑石砖','#d6cfc1',.85,0,.16)
        P([(side*u,v) for u,v in ((edge-.23,-3.67),(edge+2.37,-3.67),
            (edge+2.37,3.9),(edge-.23,3.9))],-.052,.096,stone)
        # 三号门左侧紧邻内环路圆角；贝岗门两侧坡道较长，随校道轻微转弯。
        start=-.23
        curb=()
        if no==3 and side<0:
            start=.018
            curb=[(4.2,.092),(4.8,.428),(reach,.633)]
        if no==4:
            curb=([(5,0),(13,.49),(reach,.59)] if side<0 else [(9.65,0),(reach,.26)])
        apron(side,edge+start,edge+2.37,3.9,reach,.044,stone,edge+1.86,curb)
        apron(side,edge-.23,edge+2.37,-3.67,-5.27,.044,stone,edge+1.84)
        B(side*(edge-.147),0,.044,.145,6.81,.026,plaster)
        for f in (-1,1):
            B(lane+f*.962,.115,.044,.135,7.57,.004,kerb)
            if no==3:
                # 三号门从转轴靠车道的一侧通过，等候线顺着固定开口的中心。
                pathx=lane-side*.39
                B(pathx,f*1.477,.044,.643,.3,.006,amber)
                for k in range(-4,5):
                    for j in range(-2,3):
                        O(pathx+k*.064,f*1.477+j*.06,.05,.013,.004,amber,8)
                B(pathx,f*1.156,.044,.665,.058,.005,light)
                for y in (1.93,2.52,3.11,3.64):
                    B(lane,y*f,.044,1.786,.011,.003,joint)
                B(lane,f*2.764,.044,.009,1.738,.003,joint)
                continue
            # 机身两端有独立的矮扶栏，弯管脚与圆形底座。
            for t in (-1,1):
                rx=lane+f*.936
                for y in (.36,1.69):
                    O(rx,t*y,.048,.079,.024,steel)
                    O(rx,t*y,.072,.044,.038,iron)
                    for k in (-1,1):O(rx+k*.06,t*y,.072,.008,.01,iron,6)
                # 弯头与直段共用截面，近看没有逐节拼管的端盖黑缝。
                points=[(.36,.091,0)]
                for j in range(9):
                    a=j*pi/16
                    points.append((.48-.12*cos(a),.868+.12*sin(a),a))
                for j in range(9):
                    a=j*pi/16
                    points.append((1.57+.12*sin(a),.868+.12*cos(a),pi/2+a))
                points.append((1.69,.091,pi))
                tube=[]
                for y,z,a in points:
                    for j in range(12):
                        b=j*pi/6
                        r=.025*sin(b)
                        tube.append(xyz(*p(rx+.025*cos(b),t*y+r*cos(a),z-t*r*sin(a))))
                quads=[]
                for i in range(0,len(tube)-12,12):
                    for j in range(12):
                        left,right=i+j,i+(j+1)%12
                        quads.append((left,left+12,right+12,right))
                emit(tube,quads,steel)
                R((rx,t*.36,.427),(rx,t*1.69,.427),.015,steel,8)
                for y in (.22,.69):B(lane+f*.246,t*y,.044,.48,.445,.003,sand)
            # 预警触感砖，横向亮边和落客区地面分缝。
            B(lane,f*1.48,.044,.94,.312,.006,amber)
            for k in range(-7,8):
                for j in range(-2,3):
                    O(lane+k*.06,f*1.48+j*.06,.05,.013,.004,amber,8)
            for y in (1.93,2.52,3.11,3.64):B(lane,y*f,.044,1.786,.011,.003,joint)
            B(lane,f*2.764,.044,.009,1.738,.003,joint)
            B(lane,f*1.166,.044,1.01,.061,.005,light)

    home=True
    for no in (3,4):
        u,v,ang,w=homes[no]
        p,B,R,O,F,P,T=frame(u,v,ang)
        edge=resident_edge(w)
        name='生活区3号门 · 风采园' if no==3 else '生活区4号门 · 贝岗门'
        begin(groupname,name+' · 临街门柱和铁栏')
        for s in (-1,1):
            out=edge+(7.1 if s==1 else 3.95)
            a=s*(out+.167)
            gate_wings.append((no+1,p(a,0)[:2],p(s*(out+1.5),0)[:2]))
            reach=({-1:4.99,1:7.53} if no==3 else {-1:13.87,1:10.61})[s]
            entry_lane(s,edge,reach)
            # 只在闸机以外布置固定铁扇，门内外不再有横穿人行口的栅栏。
            pillar(s*edge)
            n=2 if s==1 else 1
            corners=[s*(edge+2.32+(out-.1-edge-2.32)*j/n) for j in range(n+1)]
            for x in corners:pillar(x)
            for a,b in zip(corners,corners[1:]):leaf_panel((a+s*.069,0),(b-s*.069,0))
            for z in (.29,1.97):B(s*(out+.037),0,z,.136,.042,.05,charcoal)
        if no==4:
            B(-edge-3.554,-1.736,-.051,2.372,3.79,.095,stone)
            watch_box(-edge-3.569,-1.583)
            pedestrian_sign(-edge-2.384,-3.221)
        marker_x=-edge-3.135
        B(marker_x,.086,1.394,1.381,.063,.53,trim)
        B(marker_x,.122,1.415,1.335,.02,.487,blue)
        for sx in (-.635,.635):
            for z in (1.448,1.87):
                R((marker_x+sx,.131,z),(marker_x+sx,.144,z),.012,steel,8)
        T('生活区'+str(no)+'号门',marker_x,.148,1.727,.216,trim)
        T('风采园' if no==3 else '贝岗门',marker_x,.148,1.514,.157,trim)
        end_gate(flush(),no)
        for s,hand in ((-1,'左'),(1,'右')):
            cx=s*(edge+1.16)
            device=name+' · '+hand+'侧人行闸机'
            if no==3:
                begin(groupname,device+' · 黑色全高转闸')
                def begin_rotor():
                    end_gate(flush(),no)
                    begin(groupname,name+' · '+hand+'侧转子')
                full_height_turnstile(cx,s,B,R,O,F,P,begin_rotor)
                rotor=flush()
                pivot=Vector(xyz(*p(cx,0)))
                rotor.data.transform(Matrix.Translation(rotor.location-pivot))
                rotor.location=pivot
                rotor.lock_rotation=(True,True,False)
                rotor['独立转子']=True
                rotor['转动说明']='绕自身 Z 轴旋转，每 120° 一格'
                end_gate(rotor,no)
            else:
                begin(groupname,device)
                pedestrian_gate(cx,s,B,R,O,F,P)
                end_gate(flush(),no)
        begin(groupname,name+' · 车闸及人行道')
        if no==3:
            # 门扇关闭见 J08，按通车状态将两侧各两折向内收起。
            for s in (-1,1):
                q=[(s*(edge-.083),0),(s*(edge-.875),-1.791),(s*(edge-1.645),0)]
                for a,b in zip(q,q[1:]):leaf_panel(a,b,True)
                for x in (3.54,edge+.16,edge+2.11):motor_block(s*x,2.768)
            stripe(0,-2.5,6.904,.171)
            for j in range(-4,5):stripe(j*.771,2.883,.395,2.382)
        else:
            q=[(edge-.083,0),(1.82,0),(-.132,0),(-1.92,-.82),(-edge+.083,0)]
            for a,b in zip(q,q[1:]):leaf_panel(a,b,True)
            # 红白隔离杆在左右两条行人通道前止步，沿街可分别进入两侧。
            for j in range(-4,5):
                x=j*.93
                O(x,3.922,-.073,.069,.975,signal)
                O(x,3.922,-.014,.109,.042,iron)
                for z in (.166,.58):O(x,3.922,z,.071,.178,light)
                O(x,3.922,.901,.071,.026,iron)
                O(x,3.922,.333,.081,.074,iron)
            R((-3.72,3.922,.369),(3.72,3.922,.369),.033,steel,10)
            stripe(0,-1.363,6.95,.158)
            for j in range(-4,5):stripe(j*.741,2.033,.372,2.973)
        end_gate(flush(),no)

    # B04. Inscription sits on the flat portion of an irregular weathered stone, surrounded by hand-placed bedding.
    rng=Random(721)
    home=False
    begin(groupname,'教学区东南门 · 题名石与花坛')
    p,B,R,O,F,P,T=frame(1295,1998,-67)
    granite=[mat('校名石 · '+k,c,.91,0,.4) for k,c in [('黄锈石','#c69364'),('晒面','#d3a578'),('背阴','#ad7450'),('斑驳','#bb875b')]]
    base=mat('校名石 · 红花岗岩','#b57a68',.84,0,.31)
    turf=mat('校名石 · 草坪','#88984b',.9,0,.24)
    leaf=[mat('门前灌木 · '+k,c,.91,0,.2) for k,c in [('新梢','#84954b'),('荫面','#425d2a'),('叶面','#60783d')]]
    def outline(rx,ry):
        return [(rx*cos(2*pi*j/40),ry*sin(2*pi*j/40)-.35) for j in range(40)]
    P(outline(7.67,3.61),-.052,.222,plaster)
    P(outline(7.52,3.46),.169,.044,turf)
    P([(-2.76,-1.22),(2.76,-1.22),(2.98,2.76),(-2.98,2.76)],.199,.046,'#d9cebd')
    B(0,0,.245,5.43,1.52,.345,base)
    B(0,0,.589,5.48,1.59,.05,'#ca9480')
    form=[(-1.15,.621),(1.21,.625),(1.51,.792),(1.719,1.03),(2.084,1.3),(2.35,1.39),(2.48,1.68),(2.456,2.06),
          (2.51,2.64),(2.409,2.99),(2.212,3.142),(1.64,3.104),(1.35,3.151),(.55,3.143),(.02,3.106),(-.452,3.061),
          (-.94,3.09),(-1.69,3.101),(-2.114,3.026),(-2.319,2.917),(-2.459,2.71),(-2.5,2.431),(-2.469,2.035),(-2.277,1.647),
          (-2.133,1.368),(-2.02,1.052),(-1.844,.923),(-1.422,.766)]
    rings=[]
    for scale,y in [(.8,.65),(.933,.46),(1.0,.075),(.976,-.342),(.875,-.661)]:
        rings.append([(x*scale,y+ (0 if scale==.8 else rng.uniform(-.07,.07)),1.946+(z-1.946)*scale) for x,z in form])
    F(rings[0],granite[0])
    F(rings[-1][::-1],granite[3])
    for k in range(4):
        for j in range(len(form)):
            a,b,c,d=rings[k][j-1],rings[k+1][j-1],rings[k+1][j],rings[k][j]
            cols=(0,1,1,3) if a[2]>2.57 else (0,2,3,0)
            F([a,b,c],granite[rng.choice(cols)])
            F([a,c,d],granite[rng.choice(cols)])
    T('广东外语外贸大学',0,.668,2.065,.567,'#c82721',font='simkai',scale=.87)
    for s in (-1,1):
        for x,y in ((3.8,.47),(5.67,.33),(4.89,-1.51)):
            x*=s
            O(x,y,.18,.059,.6,'#77513f')
            tuft(x,y,1.02,.69,.72,1.37,leaf,10)
            for i in range(13):
                a=i*2*pi/13
                tuft(x+.526*cos(a),y+.53*sin(a),1.09+rng.uniform(-.34,.31),.243,.235,.53,leaf,6)
        for i in range(2):
            for j in range(15):
                x=s*(3.13+.169*j)
                y=2.56-(x*x-9)*.044-.19*i
                O(x,y,.206,.079,.142,'#905142',8)
                tuft(x,y,.399,.111,.109,.162,leaf,5)
                tuft(x+.011,y,.49,.066,.067,.097,['#d8394a','#f18382','#f7b2aa','#b42c3d'],4)
        x=s*6.52
        B(x,1.023,.21,.106,.11,.551,iron)
        B(x,1.023,.76,.102,.108,.113,'#fff9cf')
        B(x,1.023,.873,.133,.14,.043,iron)
    for i in range(105):
        xx,yy=rng.uniform(-2.724,2.724),rng.uniform(.86,2.54)
        O(xx,yy,.24,rng.uniform(.031,.069),rng.uniform(.017,.052),rng.choice([plaster,stone,light]),6)

build_gates()

