# -*- coding: utf-8 -*-
"""岭南校园植物。原点为主干底心，网格用当地米制，未建立场景物体。
各品种使用固定随机种子。几何细分至叶簇、掌叶及苞片，供同网格链接实例用。
"""
def campus_flora_models():
    from math import cos,sin,pi,sqrt
    from random import Random
    from mathutils import Vector as V
    import numpy as np
    flush()
    rng=Random(8001600)
    U=rng.uniform
    tau=2*pi
    golden=pi*(3-sqrt(5))
    up=V((0,0,1))
    def radial(a,r=1,z=0):
        return V((r*cos(a),r*sin(a),z))
    def palette(label,hexes,rough=.77,tone=.0):
        return [mat('园林 · '+label+str(i+1),'#'+c,rough,noise=tone)
                for i,c in enumerate(hexes.split())]
    woods=palette('樟榕树皮','483a30 605045 765f4d 675747 524b37',.92,.25)
    bark=palette('棕榈叶痕','88775d 675840 b39e78 786b53 677341',.82,.19)
    flowers=palette('簕杜鹃苞片','b92668 da3f78 ed689b aa2357 e3478b f389ac')
    pollen=mat('园林 · 花蕊','#fde8be',.68)
    palms=palette('葵叶','1b3826 294729 325c33 496931 587938 71893b 889d46 a1ad56',.58)
    needles=palette('松针','17372b 214033 2a513e 376044 486d49 5c7e4a 729155 82994a')
    botanics=[
        ('香樟 · 春梢','213d27 2b5229 345f2d 487332 5a8236 739340 8ea744 a6b857'),
        ('小叶榕 · 伞冠','182f21 21432c 27512f 396538 48773d 618647 759349 87a34f'),
        ('细叶榄仁 · 层枝','203824 304a27 3c602f 517339 6c883a 819845 9aaa5a adbc63'),
        ('高山榕 · 垂枝','192e22 233d25 2b502a 355c31 446936 567e3c 6b8c41 83a34f'),
        ('朴树 · 斜干','293a23 334b25 425e2d 567037 6a843f 829947 96ad4a aab75c'),
        ('秋枫 · 展冠','1e3827 27452c 345533 4b6d35 5d7b39 718f40 859a4e 9ca752')]
    foliage=[palette(name,p) for name,p in botanics]
    def tone(cols,f):
        return cols[min(len(cols)-1,max(0,int(f)))]
    # 以干基坐标直接提交顶点，接口无需先生成临时对象再解除场景链接。
    class Crown:
        def __init__(self):
            self.v=[];self.f=[];self.s={};self.m=[]
        def add(self,pts,idx,col):
            k=len(self.v)
            self.v.extend(tuple(p) for p in pts)
            self.f.extend(tuple(k+j for j in faceids) for faceids in idx)
            self.m.extend([self.s.setdefault(col,len(self.s))]*len(idx))
        def tri(self,a,b,c,col):
            n=len(self.v)
            self.v.extend((tuple(a),tuple(b),tuple(c)))
            self.f.append((n,n+1,n+2));self.m.append(self.s.setdefault(col,len(self.s)))
        def finish(self,name,height,diam):
            v=np.array(self.v,dtype=np.float32)
            span=np.ptp(v,axis=0)
            # 保留自然偏冠，不把干基移动到包围盒中心。
            scales=[diam/span[0],diam/span[1],height/v[:,2].max()]
            v*=np.array(scales,dtype=np.float32)
            me=bpy.data.meshes.new('岭南植物 · '+name)
            me.from_pydata(v.tolist(),[],self.f)
            for c in self.s:me.materials.append(resolve(c))
            me.polygons.foreach_set('material_index',np.asarray(self.m,dtype=np.int32))
            me.update()
            me['植物原型']=name
            me['公称高度_m']=height
            me['冠径_m']=diam
            return me
    def wood(p,q,r,t,c,n=5):
        diff=q-p
        if diff.length<.0005:return
        d=diff.normalized()
        tangent=d.orthogonal().normalized()
        lateral=d.cross(tangent)
        rr=[cos(tau*j/n)*tangent+sin(tau*j/n)*lateral for j in range(n)]
        pts=[p+x*r for x in rr]+[q+x*t for x in rr]
        fs=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        if r>.14:fs.append(tuple(range(n-1,-1,-1)))
        if t>.04:fs.append(tuple(range(n,2*n)))
        crown.add(pts,fs,c)
    def blade(start,direction,w,colour,fold=.18):
        # 折叶的两条叶缘不对称，叶面沿中肋轻微折起。
        l=direction.length
        if l<.001:return
        side=up.cross(direction).normalized()*w
        mid=start+direction*.43
        root=start+direction*.36+up*(fold*l)
        tip=start+direction
        crown.add((start,mid+side,tip,mid-side*.86,root),
                  [(0,4,1),(4,2,1),(4,0,3),(2,4,3)],colour)
    def spray(p,r,c,shade,az,fall=.22,mini=False):
        # 阴面用长条不规则叶片补厚，外围由放射小枝的折叶打断轮廓。
        axis=radial(az)
        across=up.cross(axis)
        def local(a,b,z):
            return p+axis*(a*r)+across*(b*r)+up*(z*r)
        pleat=local(.03,.06,U(.18,.38))
        low=local(-.1,-.1,-.31)
        n=9
        border=[]
        for j in range(n):
            a=j*tau/n
            d=U(.46,.95)
            border.append(local(d*cos(a),.74*d*sin(a),U(-.23,.15)-fall*.45*cos(a)))
        for j in range(n):
            crown.tri(pleat,border[j-1],border[j],tone(c,shade+U(-1.1,.8)))
            crown.tri(low,border[j],border[j-1],tone(c,shade+U(-2.7,-.6)))
        for j in range(12 if mini else 17):
            a=az+j*golden+U(-.48,.48)
            lay=U(-.8,.8)
            q=p+radial(a,U(.12,.61)*r,lay*.32*r)
            d=radial(a+U(-.6,.6),U(.31,.74)*r,r*(lay*.45+U(-.16,.21)-fall))
            blade(q,d,U(.096,.253)*r,tone(c,shade+lay*1.4+U(-1.1,2.05)),U(.12,.29))
    def broadleaf(k):
        c=foliage[k]
        coeff=[.8,.63,.27,1.07,.91,.7][k]
        stemcol=woods[[3,1,3,3,1,2][k]]
        tilt=radial(U(0,tau),.64 if k==4 else U(.1,.34))
        p0=V((0,0,0)); p1=tilt*.26+up*.63; p2=tilt*.67+up*2.42; pivot=tilt+up*3.55
        wood(p0,p1,.42,.279,stemcol,10)
        wood(p1,p2,.285,.234,stemcol,10)
        wood(p2,pivot,.24,.19,stemcol,9)
        for j in range(7):
            a=golden*j
            wood(p1,radial(a,U(.52,1.08),.053),U(.117,.222),.049,rng.choice([stemcol,woods[0]]),6)
        p3=pivot+radial(U(0,tau),.38,1.97)
        wood(pivot,p3,.19,.14,stemcol,7)
        start=U(0,tau)
        for i in range(10):
            a=start+i*golden+U(-.3,.3)
            lo=i/9
            if i<4:root=p2.lerp(pivot,U(.18,.97))
            elif i<9:root=pivot.lerp(p3,(i-4)*.21)
            else:root=p3
            sr=[3.34,3.12,3.48,3.29,2.78,2.72,2.26,2.11,1.37,.32][i]
            sz=[5.03,5.38,5.12,5.76,6.51,7.02,7.45,7.88,8.48,9.04][i]
            if k==2:
                sz=[4.75,4.79,4.72,6.29,6.34,6.25,7.81,7.87,7.91,9.5][i]
            end=radial(a,sr*U(.88,1.04),sz+U(-.24,.29))+tilt
            elbow=root.lerp(end,.53)+radial(a+pi/2,U(-.36,.36),U(-.14,.31))
            wood(root,elbow,.17-.076*lo,.122-.05*lo,stemcol,7)
            wood(elbow,end,.13-.061*lo,.045,stemcol,6)
            if k in (1,3) and i<5:
                # 榕树气生根束，自树杈垂落。
                hang=elbow.lerp(end,U(.1,.76))
                for j in range(rng.randint(2,4)):
                    b=hang.lerp(elbow,j*.045)
                    t=b+radial(a+.1*j,.035,-U(.48,1.57))
                    wood(b,t,.019,.006,woods[2],4)
            for branch in range(5):
                b=a+branch*golden+U(-.23,.25)
                origin=elbow.lerp(end,.28+.17*branch)
                reach=U(.4,1.47)
                z=U(-.17,.59) if k==2 else U(-.22,1.11)
                tip=origin+radial(b,reach,z)
                middle=origin.lerp(tip,.56)+radial(b+1.2,U(.16,.34),.12)
                wood(origin,middle,.062,.042,stemcol)
                wood(middle,tip,.041,.014,woods[4])
                shade=U(2.22,4.57)+1.74*lo
                for j in range(4):
                    d=b+j*golden+U(-.28,.28)
                    mount=middle.lerp(tip,.37+j*.205)
                    q=mount+radial(d,U(.38,.93),U(-.34,.42)*coeff+.15)
                    wood(mount,q,.026,.011,woods[4],4)
                    spray(q,U(.54,.91),c,shade+U(-.83,.61),d,.14 if k!=3 else .39)
        return crown.finish(botanics[k][0],[10.3,9.5,10.4,10.1,10.6,9.9][k],
                            [8.81,9.67,8.66,9.1,8.55,9.46][k])
    def palm(k):
        # 分段的光滑灰褐干，环纹微凸。羽状复叶主轴上拱、叶尖下垂。
        a=U(0,tau)
        sway=radial(a,.39+.56*k)
        def loc(t):
            return sway*(t*t)+radial(a+1.46,sin(t*pi)*.14,t*9.68)
        def radius(t):
            return .169+.127*(1-t)**9+.041*t+.036*t**7
        for j in range(44):
            t=j/44;t1=(j+1)/44
            r=radius(t)
            wood(loc(t),loc(t1),r,radius(t1),rng.choice([bark[0],bark[3],bark[0]]),10)
            wood(loc(t),loc(t+.0033),r+.009,r+.009,bark[1],10)
            wood(loc(t+.0033),loc(t+.0056),r+.009,r+.003,bark[2],10)
        head=loc(1)
        wood(head-up*.88,head+up*.56,.241,.09,bark[4],9)
        for j in range(17):
            u=j/17; angle=golden*j
            p=head+up*(.42*u-.9)
            wood(p,p+radial(angle,.32,.48),.143,.097,bark[4 if j>7 else 3],6)
        offset=U(0,tau)
        for j in range(26):
            f=j/25;angle=offset+j*golden+U(-.12,.12)
            A=radial(angle);B=up.cross(A)
            fin=U(2.81,3.64)*(.76+.3*sin(f*pi)-.43*f**7)
            top=U(1.68,2.25)+1.29*f
            dip=3.97*(1-f)+.48
            lean=U(-.42,.42)
            def stem(t):
                return head+A*fin*t+B*(t*t*lean)+up*((f-.56)*.73+top*t-dip*t*t)
            tt=31 if j<23 else 24
            for i in range(tt):
                t=i/tt; t1=(i+1)/tt
                p=stem(t)
                wood(p,stem(t1),.051*(1-t)+.006,.051*(1-t1)+.006,bark[4],4)
                if t<.117:continue
                v=(stem(t1)-p).normalized()
                for s in (-1,1):
                    base=stem(t+(s+1)*.0087)
                    span=(.21+.68*sin(pi*(t-.064))**.75)*U(.77,1.14)*(1-.33*f**3)
                    side=B*s
                    shift=(.05+t*t*.41)
                    sag=U(.41,.86)+.26*(1-f)-.32*f
                    w=U(.04,.061)*(1-.29*t)
                    mpos=base+span*(side*.53+v*shift*.47+up*U(-.17,.06))
                    end=base+span*(side*.835+v*shift-up*sag+A*U(-.07,.12))
                    wm=v*(w*s)  # 成对羽片采用一致的向上法线。
                    col=palms[min(7,int(f*2.18+U(1.28,5.63)))]
                    crown.add([base-wm,base+wm,mpos+wm*.85,mpos-wm*.85,end,mpos+up*.043],
                        [(0,1,5),(0,5,3),(5,1,2),(5,2,4),(3,5,4)],col)
        return crown.finish(('皇后葵 · 直干','皇后葵 · 迎风')[k],(12.2,11.87)[k],(7.28,7.65)[k])
    def shrub(k,bloom=False):
        c=foliage[(1,2,4)[k] if not bloom else (0,3)[k]]
        zscale=1.25 if bloom else 1
        for j in range(13):
            a=j*golden
            start=radial(a,.073,0)
            tip=radial(a,.91-j*.061,(.61+.53*j/13)*zscale)
            middle=start.lerp(tip,.52)+radial(a,.13,.17)
            wood(start,middle,.042,.027,woods[3])
            wood(middle,tip,.027,.017,woods[3])
            for i in range(7):
                t=golden*i+a
                q=middle.lerp(tip,U(.46,1))+radial(t,U(.1,.47),U(-.21,.16))
                wood(tip,q,.012,.004,woods[4],4)
                spray(q,U(.32,.46),c,U(2.36,5.47)+j*.073,t,.21,True)
                if bloom and rng.random()<.76:
                    for b in range(rng.randint(5,10)):
                        a1=t+golden*b
                        bud=q+radial(a1,U(.024,.286),U(.076,.207))
                        base=bud-up*.071
                        size=U(.054,.113)
                        for j2 in range(3):
                            d=a1+j2*tau/3
                            pt=bud+radial(d,size,U(-.029,.056))
                            edge=radial(d+half,size*.413)
                            root=bud.lerp(pt,.66)
                            crown.add([base,root-edge,pt,root+edge,bud+up*.018],
                                   [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],rng.choice(flowers))
                        crown.tri(bud+radial(a1,.017),bud+radial(a1+2.09,.017),bud+radial(a1+4.19,.017,.039),pollen)
        if bloom:return crown.finish('簕杜鹃 · 花灌木'+str(k+1),2.04-k*.11,3.04+k*.11)
        return crown.finish('常绿灌丛 · '+str(k+1),[1.49,1.57,1.37][k],[2.53,2.42,2.5][k])
    def pine(k):
        # 非规则轮生枝，针梢成扇，老枝下弯、新梢上翘。
        base=V((0,0,0)); head=V((.09,-.1,7.67))
        wood(base,head,.211,.024,woods[2],9)
        for j in range(14):
            f=j/14
            anchor=base.lerp(head,.135+.85*f)
            rr=(1-f)**(.78 if k==0 else .58)
            for i in range(6):
                a=j*golden+i*tau/6+U(-.22,.22)
                far=anchor+radial(a,U(1.33,2.01)*rr,.14+f*.39-U(.24,.65)*rr)
                elbow=anchor.lerp(far,.62)-up*.17
                wood(anchor,elbow,.053*rr+.012,.025*rr+.008,woods[3],5)
                wood(elbow,far,.035*rr+.009,.009,woods[4],4)
                for s in (-1,1):
                    for n in range(5):
                        t=(n+.86)/5
                        r=(anchor.lerp(elbow,t/.62) if t<.62 else elbow.lerp(far,(t-.62)/.38))
                        shade=U(1.59,4.32)+f*1.97
                        for g in range(3):
                            angle=a+s*(.41+.6*g)+U(-.11,.11)
                            le=U(.43,.77)*(.4+rr*.86)
                            d=radial(angle,le*(1-f*.61),le*(U(.18,.71)+f*.73-.44*rr))
                            blade(r,d,le*U(.112,.255),tone(needles,shade+g*.56),.3)
                            blade(r+d*.35,d*.58+up*.143,le*.12,tone(needles,shade+g*.62+.3),.19)
        return crown.finish('松柏 · '+str(k+1),8.16-k*.4,4.06-k*.87)
    half=pi/2
    out={}
    for category,maker,count in [('tree',broadleaf,6),('palm',palm,2),('bush',shrub,3),('pink',lambda k:shrub(k,True),2),('pine',pine,2)]:
        out[category]=[]
        for k in range(count):
            crown=Crown()
            out[category].append(maker(k))
    return out
flora=campus_flora_models()

