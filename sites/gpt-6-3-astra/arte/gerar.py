"""Véspera Oca • Matrizes procedurais das ilustrações de Orvalma."""
import numpy as np, random as R, math as m, cv2 as cv, sys
from PIL import Image
from pathlib import Path

# Uma ilustração por execução. A saída fica separada dos originais do site.
scenes = {
    'scene0': (1.5, 0), 'scene1': (1.25, 1), 'scene2': (1.25, 2),
    'sino': (1.3, 1), 'ocaso': (1.2, 2)
}
if len(sys.argv) != 2 or sys.argv[1] not in [*scenes, 'folha']:
    sys.exit('Uso: python arte/gerar.py [scene0 | scene1 | scene2 | sino | ocaso | folha]')
output = Path(__file__).resolve().parent / 'renders'
output.mkdir(exist_ok=True)
name = sys.argv[1]
if name == 'folha':

    np.random.seed(27)
    w,h=980,270
    def noise(s):
        return cv.resize(np.random.randn(max(2,int(h/s)),max(2,int(w/s))), (w,h), interpolation=cv.INTER_CUBIC)
    tex=noise(1)*.067+noise(2)*.05+noise(6)*.034+noise(26)*.042+noise(76)*.05
    tex-=np.maximum(0,noise(1)+noise(4)*.46-1.16)*.26
    tex-=np.maximum(0,noise(2)+noise(9)*.5-1.72)*.21
    for i in range(142):
        y,x=np.random.randint(h),np.random.randint(w)
        cv.line(tex,(x,y),(x+np.random.randint(-10,11),y+np.random.randint(-13,14)),-np.random.rand()*.5,1)
    tex=1+tex
    tex=np.clip(tex, .03, 1.2)
    img=np.interp(np.arange(h),[0,70,160,195,240,270],[1.05,.98,.92,.79,.91,.82])[:,None]*tex
    palette=np.array([[255,248,222],[255,247,223],[255,242,209],[255,231,188],[255,224,167]])
    col=np.array([np.interp(np.arange(h),np.linspace(0,h,5),v) for v in palette.T]).T
    Image.fromarray(np.clip(img[:,:,None]*col[:,None,:],0,255).astype('uint8')).save(output / 'folha.webp',quality=91)

    sys.exit(0)
F, scene = scenes[name]
W,H=int(1920*F),int(1080*F)
cv.setNumThreads(4)
def seed(n):
    R.seed(n); np.random.seed(n)
seed(39+scene)
r=R.random
u=R.uniform
p=R.choice
b=lambda a:np.asarray(a,np.float32)
clip=lambda a:np.clip(a,0,1)
t=lambda a:a[:,:,None]
y,x=np.mgrid[:H,:W].astype(np.float32)/F
def noise(s,squash=1):
    z=np.random.randn(max(2,int(1080/s*squash)),max(2,int(1920/s))).astype('f')
    return cv.resize(z,(W,H),interpolation=cv.INTER_CUBIC)
def fb(s,n=7,g=.55,q=1):
    z=noise(s,q)
    for i in range(1,n):
        z+=noise(s/2**i,q)*g**i
    return z
def warp(a,dx,dy):
    return cv.remap(a, (x+dx)*F, (y+dy)*F,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT)
def mix(a,c,f):
    return a+(c-a)*t(clip(f))
def gauss(a,c,w,h):
    return np.exp(-((x-a)/w)**2-((y-c)/h)**2)
def glow(a,c,w,h,color):
    global im
    im+=t(gauss(a,c,w,h))*b(color)
def fog(a,c,w,h,color,factor=1):
    global im
    im=mix(im,b(color),gauss(a,c,w,h)*factor)
def smooth(z,s):
    if s<5:return cv.GaussianBlur(z,(0,0),s*F)
    return cv.resize(cv.GaussianBlur(cv.resize(z,(W//6,H//6),interpolation=cv.INTER_AREA),(0,0),s*F/6),(W,H),interpolation=cv.INTER_LINEAR)
fine=fb(9,4,.68)
grain=fb(2,2,.7)
rock=fb(60,7,.76,.51)
haze=fb(195,9,.62,1.7)
mist=fb(155,9,.6,4)
smoke=warp(fb(196,9,.64,2.2),75*haze,26*mist)
cX,cY,rad=[(1332,390,212),(1200,360,119),(1430,432,303)][scene]
d=((x-cX)**2+(y-cY)**2)**.5
base=b([[9,18,25],[10,26,36],[30,15,19]][scene])
sky=b([[166,183,180],[126,181,200],[237,129,77]][scene])
light=b([[255,186,112],[163,223,255],[255,157,65]][scene])
im=base+ t(clip(1.02-(d/905)**1.25+.07*haze))*(sky-base)
im+=t(clip((y-310)/560)*gauss(1300,645,800,570))*(sky-base)*.29
atten=clip((1100-d)/700)
im=mix(im,light, np.exp(-(d/(rad*1.57))**2)*.86)
im+=t(np.exp(-abs(d-rad)/96))*b((40,26,17))
# swirling luminous vapour
cloud=fb(310,9,.64,1.6)
cloud=warp(cloud,haze*36+fine*2,smoke*28+fine)
edge=cloud-np.roll(cloud,(-5,-9),(0,1))
c=cloud*.56+smoke*.42+edge*.3+.04*fine
im+=t((c*34+grain*1.8)*(.18+.82*atten))*b([.93,.96,1])
im=mix(im,b([12,22,29] if scene!=2 else [36,19,27]),clip(.43-c*.33)*clip((d-rad*.95)/360)*.67)
seed(88)
def points(pts):return np.round(np.array(pts)*F).astype('int32')
def poly(pts,col):cv.fillPoly(g,[points(pts)],col)
def line(pts,col,w=1):cv.polylines(g,[points(pts)],False,col,max(1,int(round(w*F))))
def circle(a,z,r,col,w=-1):cv.circle(g,(round(a*F),round(z*F)),max(1,round(F*r)),col, -1 if w<0 else max(1,round(w*F)))
def rect(x,y,w,h,col):poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],col)
def blank():return np.zeros((H,W),np.uint8)
g=blank()
for i in range(1450):
    circle(u(0,1920),u(0,627),p([.3,.3,.5,1,1.3]),R.randint(45,222))
im+=t((g/255).astype('f')*clip(1-c*.2)*clip((d-rad)/300)) * b((112,107,92))
g=blank()
# stratified face of the moon
lunar=fb(48,7,.68)
lunar=warp(lunar,6*rock,6*fine)
marble=clip((lunar+.7*smoke+1.8)/4)
moon=b([[265,219,157],[184,227,243],[255,184,93]][scene])+t(marble)*b([13,23,38])
moon+=t((marble-.7)*26+fine*3+grain*3.4+16*(cY-y)/rad)*b([.3,.82,1])
moon-=t(clip(-lunar*.43)*clip(smoke+.68))*b([8,25,22])
im=mix(im,moon,clip(rad-d+fine*.66))
im+=t(np.exp(-abs(d-rad)/6))*b([21,16,11])
im+=t(np.exp(-abs(d-rad)/48))*b([24,13,9])
if scene==2:
    dd=((x-cX-7)**2+(y-cY+12)**2)**.5
    im=mix(im,b([27,15,20])+t(clip((y-200)/600)+cloud*.09)*b([99,41,29]),(rad-20-dd))
    im+=t(np.exp(-abs(dd-rad+19)/20))*b([75,26,16])
# streaks
veil=warp(fb(270,8,.6,6),haze*39,smoke*21+(x-1300)*.07)
im=mix(im,base,clip(veil*.75-.39+fine*.05)*clip((y-202)/440)*.82)
im=mix(im,base,clip((.56*mist+.4*smoke+.09*fine))*clip((y-336)/520)*.72)
im+=t(clip(.8-abs(veil-1.5)*1.7)*gauss(cX,cY+180,520,160))*b([25,18,12])
def rag(a,z,k,l,rough=1):
    if max(abs(a-k),abs(z-l))<2: return [(a,z)]
    amp=((a-k)**2+(z-l)**2)**.42*rough
    j=(a+k)*.5+u(-.24,.24)*amp
    o=(z+l)*.5+u(-.35,.35)*amp
    return rag(a,z,j,o,rough)+rag(j,o,k,l,rough)
def cliff(pts,col=100,rough=1):
    q=[]
    for aa,bb in zip(pts,pts[1:]):q.extend(rag(*aa,*bb,rough))
    poly(q+[pts[-1],(pts[-1][0],1160),(pts[0][0],1160)],col)
    return q
def pine(a,z,h,col):
    w=h*u(.062,.19)
    bend=u(-.067,.067)*h
    poly([(a-h*.017,z),(a+h*.014,z),(a+bend,z-h)],col)
    for side in [-1,1]:
        q=[]
        for j in range(int(h*.26)+5):
            f=r()*.86
            k=a+bend*(1-f); l=z-h+h*f
            width=w*side*(f+.1)**.67*u(.35,1.16)
            q.extend([(k,l),(k+width*.38,l+.04*h),(k+width,l+abs(width)*u(.05,.64)),(k+width*.43,l+.081*h),(k,l+.087*h)])
        poly(q,col)
def forest(pts,density,size,color):
    for a,z in pts:
        if r()<density:pine(a,z+2,u(.12,1)*size,color)
def blend(col,weight=1,tex=0,rough=0,blur=0):
    global im,g
    mask=g.astype('f')
    if rough:mask=warp(mask,(fine+.32*grain)*rough,(fine+grain)*rough*.68)
    if blur:mask=smooth(mask,blur)
    unit=clip(mask*.04)
    c=b(col)+t((mask-100)*.46*tex+(rock*4+fine*2.3+grain*2)*tex)*b([1,.89,.76])
    im=mix(im,c,unit*weight)
    g=blank()
def layer(depth,pts,size,rough=1.35):
    q=cliff(pts,100,rough)
    forest(q,.39,size,100)
    blend(base+b([5,9,14]),clip(.54+(.52-depth)*.52+(470+mist*32+smoke*33-y)/465)*.88,depth,.88,.65)
seed(47+scene)
layer(.95,[(0,0),(430,90),(633,410),(801,283),(904,471),(990,322),(1090,595),(1220,513),(1420,700),(1570,482),(1672,306),(1750,482),(1880,235),(1920,128)],7)
layer(.73,[(0,0),(270,270),(643,222),(817,508),(903,402),(1020,580),(1183,769),(1340,658),(1600,570),(1725,389),(1781,475),(1920,322)],18)
def birds(a,z,h,n,spread):
    for i in range(n):
        k=a+u(-spread,spread)
        l=z-(k-a)*.28+u(-spread*.38,spread*.38)
        w=h*u(.25,1);j=u(-.45,.4)
        poly([(k+w*f,l+w*(v+j*f)) for f,v in [(-1,-.42),(-.61,-.4),(-.3,-.31),(0,-.06),(.49,-.54),(1,-.6),(.51,-.38),(0,.16),(-.44,-.22)]],80)
birds(1335,329,8,18,134)
birds(1535,241,5,12,95)
birds(906,312,5,17,110)
blend([24,25,25],.92,0,.18)
lights=[]
def flag(a,z,w,c):
    j=u(-.8,.35)
    q=[(0,0),(.22,-.09),(.56,.05),(.8,.01),(1,-.11),(.88,.056),(.51,.1),(.86,.15),(1.15,.045),(.84,.27),(.58,.29),(.38,.18),(0,.3)]
    poly([(a+w*x,z+abs(w)*(y+j*x*.48)) for x,y in q],c)
def spire(a,z,w,h,v):
    poly([(a-w*.53,z),(a-w*.44,z-h*.08),(a-w*.31,z-h*.19),(a-w*.21,z-h*.34),(a,z-h),(a+w*.29,z-h*.24),(a+w*.54,z)],v)
    poly([(a,z-h),(a+w*.47,z),(a+w*.26,z)],v+33)
    for f in [.09,.12,.37,.5,.55,.78,.82]:
        ww=w*(.54-.52*f)**1.65*1.6
        rect(a-ww,z-h*f,ww*2,w*.023,v+10)
    line([(a,z-h),(a,z-h*1.18)],v,w*.02)
    circle(a,z-h*1.01,w*.047,v)
    if w>15:
        line([(a-w*.135,z-h*1.066),(a+w*.135,z-h*1.066)],v,.7)
        if r()<.14 and not 1415<a<1495:flag(a,z-h*1.14,-w*1.03,v)
def lancet(a,z,w,h,c):
    poly([(a-w*.5,z),(a-w*.5,z-h*.68),(a-w*.36,z-h*.84),(a,z-h),(a+w*.4,z-h*.8),(a+w*.5,z-h*.69),(a+w*.5,z)],c)
def tower(a,z,w,h,v=100,main=False):
    l=z-h
    rect(a-w*.5,l,w,h,v)
    rect(a+w*.17,l,w*.33,h,v+17)
    rect(a-w*.48,l,w*.16,h,v-7)
    cap=u(1.55,3.4)*w
    if main:cap=2.13*w
    if main or r()>.17:spire(a,l,w*1.21,cap,v-5)
    if w<6:return
    for f in [0,.04,.12,.71,.76,1.04,1.13,1.19,1.95,2.75]:
        yy=l+f*w
        if yy>z:break
        rect(a-.58*w,yy,1.16*w,u(.025,.06)*w,v+p([-12,7,21]))
        for i in range(10):rect(a+(-.53+i*.11)*w,yy-.04*w,w*.03,w*.12,v+5)
    for f in [-.48,-.25,.25,.48]:
        o=a+f*w
        rect(o-w*.04,l,w*.07,h,v+11)
        if w>14:
            spire(o,l+w*.08,w*.16,cap*u(.14,.52),v)
            if abs(f)>.4:rect(o-w*.079,l,w*.16,w*.83,v-8)
    for i in range(int(h//(w*.8))+1):
        for f in [-.35,-.11,.11,.35]:
            yy=l+w*(.65+i*.85)
            if yy>z:break
            o=a+f*w
            lancet(o,yy,w*.112,w*.42,v-36)
            if r()<.16:lights.append((o,yy-w*.19,w*u(.015,.04),w*u(.07,.26)))
    if not main:return
    for f in [-.55,.55]:
        for j in range(2):
            k=a+f*w*(j+1)
            yy=l+w*(.7+j*.69)
            tower(k,z,w*(.36-j*.11),z-yy,v-6)
            line([(k,yy),(k+f*w*.94,yy+w*.98)],v,w*.066)
    circle(a,l+w*1.42,w*.195,v-38)
    circle(a,l+w*1.42,w*.162,v+28,w*.016)
    for phi in np.arange(0,3.2,.3927):
        dx,dy=m.cos(phi)*w*.18,m.sin(phi)*w*.18
        line([(a-dx,l+w*1.42-dy),(a+dx,l+w*1.42+dy)],v+9,w*.014)
def bridge(a,z,end,step,v=90):
    rect(a,z-6,end-a,16,v)
    line([(a,z-10),(end,z-10)],v,1.3)
    for k in range(a,end,6):rect(k,z-14,1.8,14,v)
    for k in range(a,end,step):
        for s in [-1,1]:
            poly([(k,z),(k+s*step*.52,z),(k+s*step*.51,z+10),(k+s*step*.32,z+step*.23),(k+s*step*.19,z+step*.43),(k+s*step*.13,z+step*.71),(k+s*step*.1,1040),(k,1040)],v)
        rect(k-3,z,5,370,v+28)
        if r()<.72:spire(k,z,9,u(18,53),v)
def cable(a,z,x,y,c):
    line([(a+(x-a)*i/40,z+(y-z)*i/40+m.sin(i*m.pi/40)*abs(x-a)*.26) for i in range(41)],c,.62)
def lights_on(bright=1):
    global im,g,lights
    for a,l,w,h in lights:
        lancet(a,l+h*.5,w,h,R.randint(81,248))
    q=g.astype('f')/255
    im+=t((q+smooth(q,2)*.85+smooth(q,6)*1.55)*bright)*b([241,139,45])
    lights=[]
    g=blank()
def town(a,z,w,h,n):
    for j in range(n):
        k=u(-1,1); ww=u(.14,1)*h
        tower(a+k*w,z+u(0,50),ww*u(.078,.27),ww*(1.16-abs(k)*.52),R.randint(70,120))
def citadel(a,z,s):
    town(a,z,231*s,174*s,61)
    cliff([(a-305*s,z+143*s),(a-126*s,z-34*s),(a,z-127*s),(a+101*s,z-53*s),(a+163*s,z+45*s),(a+273*s,z+133*s)])
    tower(a-66*s,z,43*s,234*s)
    tower(a+80*s,z,29*s,196*s)
    tower(a-33*s,z,27*s,252*s)
    tower(a+42*s,z,33*s,268*s)
    tower(a,z,56*s,329*s,95,True)
    cable(a-67*s,z-258*s,a,z-325*s,85)
    cable(a,z-340*s,a+111*s,z-150*s,85)
    town(a,z+40*s,174*s,158*s,41)
    bridge(round(a+120*s),round(z+19*s),1800,round(s*102))
if scene!=1:
    seed(29)
    town(1607,657,118,162,51)
    tower(1624,608,30,246,105,True)
    tower(1565,593,18,164)
    bridge(1100,584,1710,81)
    blend([42,51,56],clip(.58+(540-y+mist*34+smoke*20)/308)*.85,.31,.84,.5)
    lights_on(.37)
    glow(1390,631,410,117,[43,29,16])
    seed(764)
    citadel(1136 if scene==0 else 1345,617 if scene==0 else 697,.9 if scene==0 else 1.17)
    blend([22,30,33] if scene==0 else [39,23,27],clip(.96+(483-y+mist*11+smoke*31+fine*2)/265),.73,.81,.34)
    lights_on(.83)
    fog(1314,743,419,88,[166,163,135],.65)
    town(981,733,226,177,60)
    tower(1001,748,33,208,86,True)
    bridge(1097,716,1630,108)
    cliff([(495,481),(798,650),(1060,670),(1140,730),(1230,916)])
    blend([12,22,28],clip(.91+(631+mist*27+smoke*26-y)/254),.7,.8,.51)
    lights_on(.94)
    glow(1240,784,228,105,[62,34,16])
    q=cliff([(1310,822),(1531,710),(1739,469),(1854,432),(1927,246)])
    forest(q,.68,46,81)
    tower(1733,547,28,152,91,True)
    blend([13,21,25],clip(1+(599+mist*14+smoke*20-y)/325),.78,1.1)
    lights_on()
    glow(1477,554,178,140,[20,17,9])
else:
    q=cliff([(0,332),(525,512),(741,461),(1020,755),(1270,647),(1744,693),(1922,441)])
    forest(q,.7,165,101)
    blend([9,17,24],clip(.88+(511+mist*29+smoke*23-y)/361),.54,.9)
    glow(1260,574,470,146,[12,50,65])
def save(name,im):
    final=Image.fromarray(np.clip(im,0,255).astype('uint8'))
    final.save(output / (name+'.webp'),quality=89,method=5)



def branch(a,z,w,h,angle,level,col,lean=0):
    pts=[(a,z)]
    for i in range(7):
        angle+=u(-.36,.32)+lean
        a+=h*m.sin(angle)/7;z-=h*m.cos(angle)/7
        pts.append((a,z))
        line(pts[-2:],col,w*(1-i/8))
        if level>0 and ((i>0 and r()<.42) or i==6):
            branch(a,z,w*.58,h*u(.29,.69),angle+p([-1,1])*u(.22,.96),level-1,col,lean*.7)
        if level<2 and r()<.23:
            line([(a,z),(a+u(-7,7),z-u(2,12))],col)
def trunk(a,z,h,col):
    k=a
    for j in range(8):
        l=z-j*h/8
        width=h*.09*(1-j/9)
        k+=u(-width*.67,width*.67)
        line([(a,l),(k,l-h/8)],col,width)
        for s in [1,-1]:
            if r()<.76:
                branch(k,l-h/9,width*.32,h*u(.12,.4),s*u(.94,1.67),4,col,-s*.082)
        a=k
def wayside(a,z,h,v):
    w=h*.08
    line([(a,z),(a,z-h)],v,w)
    line([(a-w*3,z-h*.75),(a+w*3,z-h*.75)],v,w*.76)
    circle(a,z-h*.75,w*1.66,v,1.3)
    poly([(a-w,z-h),(a,z-h-w*2),(a+w,z-h)],v)
    line([(a+w*2.65,z-h*.75),(a+w*2.65,z-h*.52)],v,.7)
    rect(a+w*2.15,z-h*.54,w*.94,w*1.52,v)
    lights.append((a+w*2.65,z-h*.5,w*.43,w*.91))
def lamp(a,z,size):
    for w,col in [(5,(72,18,1)),(2.2,(156,54,5)),(1.3,(107,52,6)),(.69,(225,131,23)),(.35,(255,167,67))]:
        glow(a,z,size*w,size*w*1.1,col)
if scene==1:
    seed(312)
    q=cliff([(0,321),(715,474),(956,773),(1060,834),(1350,806),(1690,730),(1930,425)])
    forest(q,.35,107,91)
    for a,z,h in [(1750,723,738),(1630,780,451),(943,785,693),(865,750,534),(1039,830,318)]:
        trunk(a,z,h,85)
    blend([12,25,35],clip(.96+(474+mist*29+smoke*29-y)/411),.59,.76)
    for a,z in [(1284,246),(1395,306),(1060,283),(1198,591),(1541,487),(1642,270)]:
        line([(a,0),(a,z)],80)
        poly([(a-8,z),(a,z-12),(a+8,z),(a+4,z+27),(a,z+58),(a-4,z+27)],100)
        lights.append((a,z+17,3,24))
    for i in range(72):wayside(u(920,1760),u(830,960),u(35,143),85)
    blend([9,19,26],.79,.52,.4)
    lights_on(1.2)
    fog(1400,808,316,108,[138,185,186],.56)
    glow(1305,625,187,272,[62,58,45])
else:
    seed(67)
    q=cliff([(0,56),(550,391),(792,697),(924,865),(1155,921),(1296,975)])
    forest(q,.52,103,99)
    blend([11,20,24],clip(1+(710+mist*24+smoke*28-y)/369),.56,.91)
    fog(1256,858,186,85,[173,141,112],.49)
    glow(1364,635,115,144,[40,38,27])
    if scene==2:
        tower(975,913,55,467,89,True)
        bridge(765,694,1566,209)
        tower(1770,819,102,377,100,True)
        blend([24,15,20],clip(.97+(590+mist*24+smoke*30-y)/410),.67,.9)
        lights_on(1.3)
        fog(1380,715,184,212,[255,146,73],.47)
seed(817)
q=cliff([(1541,932),(1585,858),(1650,817),(1760,688),(1930,588)])
forest(q,.41,115,93)
for a,z,h in [(1882,674,241),(1793,715,114),(1764,731,87),(1714,790,107),(1729,795,52)]: wayside(a,z,h,83)
blend([9,17,22],clip(.98+(559+mist*17+smoke*19-y)/620),.54,.96)
lights_on(1.43)
# Framing dead branches
seed(1002)
branch(2020,1,52,367,-2.06,5,91,-.07)
branch(1937,678,32,280,-.1,4,90,-.134)
branch(1982,242,18,214,-1.43,4,93,.067)
branch(266,589,48,671,.08,6,91)
branch(0,627,79,380,.75,5,80)
blend([7,13,17],.91,.36,.53)
# Near bank, hillside in slaty shale
seed(17)
cl=cliff([(-3,482),(355,631),(695,837),(856,909),(1125,1005),(1292,958),(1320,906),(1286,894),(1344,887),(1356,865),(1410,866),(1458,866),(1549,876),(1612,838),(1669,853),(1797,790),(1938,746)],86,.88)
for a,l in cl:
    if r()<.6:
        h=u(1,45)
        w=h*u(.46,2)
        v=R.randint(88,153)
        poly([(a-w*.52,l),(a,l-h*.19),(a+w*.47,l-h*.18),(a+w,l+6),(a+w*.92,l+h),(a+w*.2,l+h*1.7)],v-29)
        poly([(a-w*.52,l),(a,l-h*.19),(a+w*.47,l-h*.18),(a+w,l+6)],v)
        line([(a-w*.52,l),(a,l-h*.19),(a+w*.37,l-h*.18)],v+35,.98)
    if a<1292 or a>1515:
        if r()<.27:
            for i in range(R.randint(2,25)):
                h=u(2,49);k=a+u(-12,13)
                poly([(k-1.3,l+4),(k+u(-17,19),l-h),(k+1.7,l+6)],R.randint(75,128))
        if r()<.045:
            branch(a,l+5,2,u(21,86),u(-.5,.79),2,95)
for i in range(395):
    a=u(1080,1920);z=u(871,1080);w=u(9,145)
    if a<1270 and z<1010:continue
    if a<1340 and z<922:continue
    pts=rag(a,z,a+w,z-u(-7,27))
    line(pts,R.randint(70,123),u(1,7))
forest([(a,z) for a,z in cl if a<900],.24,206,86)
blend([10,16,19],1,.6,.9)
# ember trail
def sparks(n,a0,a1,z0,z1,size):
    global g,im
    for i in range(n):
        a,l=u(a0,a1),u(z0,z1)
        w=max(.3,size*(r()**5))
        line([(a,l),(a+w*u(-1,1.6),l-w*u(.4,2.1))],R.randint(50,241),w)
    q=g.astype('f')/255
    im+=t(q)*b([295,135,47])+t(smooth(q,3)+smooth(q,7)*1.42)*b([425,116,13])
    g=blank()
sparks(290,500,1920,584,1060,2)
sparks(91,1150,1680,689,1000,2.7)

if name in ('sino', 'ocaso'):
    seed(420)
    if scene==1:
        def chain(a,z,end,top,w):
            dl=m.hypot(a-end,z-top)
            n=round(dl/(w*1.45))
            angle=m.degrees(m.atan2(top-z,end-a))
            for i in range(n+1):
                k=a+(end-a)*i/n;j=z+(top-z)*i/n
                for rr,c in [(1,112),(.84,65),(.54,43)]:
                    cv.ellipse(g,(int(k*F),int(j*F)),(int(w*F*rr),int(w*(.49 if i%2 else .28)*F*rr)),angle,0,360,c,max(1,round(F*w*.2)))
        for a,z,end,h,w in [(1053,169,932,-14,12),(1470,183,1584,-37,12),(1222,218,1222,-41,30),(1293,227,1293,-40,30),(1554,-46,1966,181,14),(1132,-22,657,203,11)]:
            chain(a,z,end,h,w)
        def bell(x,z,w,h):
            def arc(level,rx,ry,c,weight):
                cv.ellipse(g,(int(x*F),int((z+h*level)*F)),(round(rx*w*F),round(ry*h*F)),0,0,360,c,max(1,round(weight*F)))
            for k in [-.36,-.22,.0,.22,.36]:
                cv.ellipse(g,(round((x+w*k)*F),int((z+h*.09)*F)),(round(w*.09*F),round(h*.165*F)),0,0,360,78,round(26*F))
            rect(x-w*.77,z-38,w*1.54,35,61)
            for i in range(13):line([(x-w*.76,z-38+i*2.8),(x+w*.76,z-41+i*2.8)],R.randint(62,101))
            for f in [-.73,-.68,-.36,-.1,.1,.36,.68,.73]:
                rect(x+w*f-5,z-52,10,51,92)
            def profile(f):
                return .52*(1-np.exp(-f*25))**.55+.074*f+.143*f*f+.3*f**10
            for k in np.arange(0,1,1/(h*F)):
                rr=profile(k)
                arc(k,rr,.015+k*.078,95,3)
            for f in [.035,.062,.099,.137,.149,.22,.224,.228,.26,.266,.29,.707,.716,.753,.811,.839,.85,.866,.89,.94,.976,.991]:
                ww=profile(f)
                for offset,c,weight in [(-.004,65,3),(0,144,2),(.004,83,2)]:
                    arc(f+offset,ww+.014,.015+f*.078,c,weight)
            for i in range(-8,9):
                o=i*m.pi/17
                def pos(f,l=0):
                    return (x+(w*profile(f))*m.sin(o+l),z+h*(f+(.015+f*.078)*m.cos(o+l)))
                for f in [.18,.78,.917]:
                    circle(*pos(f),4,64)
                    circle(*pos(f),2.6,144)
                if abs(i)<8:
                    for f in [.32,.676]:
                        line([pos(f-.024),pos(f,-.045),pos(f+.024),pos(f,.045),pos(f-.024)],155,1.34)
                    for s in [-1,1]:
                        line([pos(.368),pos(.413,.071*s),pos(.571,.071*s),pos(.626)],53,4)
                        line([pos(.368),pos(.413,.071*s),pos(.571,.071*s),pos(.626)],124,1.85)
                    line([pos(.406),pos(.57)],130,1.41)
                    poly([pos(.433),pos(.49,.029),pos(.559),pos(.49,-.029)],128)
            cv.ellipse(g,(int(x*F),int((z+h)*F)),(round(1.02*w*F),round(.089*h*F)),0,0,360,16,-1)
            arc(1,1.03,.093,120,4)
            arc(1,1.01,.088,49,3)
            rect(x-24,z+h,48,108,57)
            circle(x,z+h+95,43,72)
            poly([(x-35,z+h+117),(x+35,z+h+117),(x,z+h+185)],78)
            return profile(clip((y-z)/h))
        profile=bell(1250,236,251,468)
        mask=warp(g.astype('f'),fine*.57,grain*.72)
        unit=clip(mask*.2)
        d=(x-1250)/(profile*251+1)
        patina=warp(fb(26,5,.61),fine*3,rock*4)
        rim=np.exp(-abs(d+.89)*15)*.86+np.exp(-abs(d-.95)*13)*.45
        gleam=(.77*np.exp(-((d+.66)/.31)**2)+.32*np.exp(-((d-.77)/.23)**2)+.22*np.exp(-((d+.26)/.12)**2))
        vig=clip((mask/95)**2)*clip((y-54)/260)
        strike=clip((mask-78)*.038)
        lum=((mask/102)**2*(gleam*.56+rim*.85+.073))*(1+patina*.2+grain*.064+rock*.109)
        metal=b([6,11,13])+t(lum*vig)*b([190,115,54])+t(strike*clip(.76+rock*.38)*vig)*b([51,42,19])+t((patina+fine)*2+5)*b([.65,1,.95])
        metal=mix(metal,b([35,52,45]),clip((patina-.19)*.6)*vig*.8)
        im=mix(im,metal,unit)
        g=blank()
        for a,z,h in [(950,4,118),(885,12,268),(1628,28,211),(1742,-11,363)]:
            branch(a,z,h*.1,h,m.pi,4,79,.057)
        blend([7,13,17],.91,.36,.55)
        glow(974,712,126,158,[146,59,11])
        lamp(1006,692,6)
        sparks(265,766,1660,594,1044,3.4)
        im*=t(clip((y+170)/427)*clip((1230-y)/434))
        im+=t(grain*2.1+fine*.9)
        save('sino',im[:,int(F*682):int(F*1782)])
    else:
        for a,z,h in [(1110,940,233),(979,947,183),(699,795,64),(1690,870,186),(434,790,135),(1239,959,87)]:
            wayside(a,z,h,97)
        blend([14,13,17],.98,.48,.85)
        lights_on()
        sparks(280,5,1920,229,970,2.9)
        im*=t(clip((y+170)/360)*clip((1280-y)/382))
        im+=t(grain*2.1+fine*.9)
        save('ocaso',im[:,::-1])

else:
    # Ilca com a lanterna

    def hero(a,z,s):
        global g,im
        # local (0,0) hood, feet at y=357, seen from behind
        g=np.zeros((H,W,3),np.uint8)
        def tr(pts):return [(a+k*s,z+l*s) for k,l in pts]
        def P(col,*pts):poly(tr(pts),col)
        def L(w,col,*pts):line(tr(pts),col,w*s)
        def O(k,l,w,c,v=-1):circle(a+k*s,z+l*s,s*w,c,v*s)
        black=(8,11,15);red=(122,26,16);wine=(45,14,15);deep=(20,15,19);edge=(243,126,53);o=(184,98,41)
        # boots
        for off,direction in [(-14,-1),(26,1)]:
            k=off;d=direction
            def boot(c,*pts):P(c,*[(k+x*d,y) for x,y in pts])
            boot(black,(-22,187),(22,181),(23,222),(18,253),(23,261),(21,272),(27,289),(23,324),(25,339),(39,347),(39,354),(14,356),(8,349),(4,351),(3,339),(5,318),(-1,279),(-4,260),(-12,241))
            boot((49,40,35),(21,267),(24,272),(21,299),(19,284),(6,277),(22,275))
            boot((39,29,24),(3,327),(19,322),(4,331))
            boot((26,26,27),(4,280),(10,314),(7,324),(2,297))
        L(1.5,o,(-42,348),(-53,347),(-38,340),(-35,319),(-42,289),(-36,276))
        # undergarment tatters
        P(black,(-40,120),(42,160),(64,213),(89,266),(106,279),(82,274),(105,300),(54,281),(69,303),(35,287),(41,302),(-4,286),(-14,306),(-22,287),(-55,301),(-52,283),(-69,285),(-57,244),(-70,270),(-65,240),(-53,184))
        # arms
        P(black,(-20,44),(-47,63),(-52,82),(-62,119),(-88,132),(-99,130),(-108,139),(-104,149),(-92,151),(-85,145),(-70,152),(-46,143),(-21,121),(2,161),(45,105),(35,63))
        P((56,39,29),(-51,89),(-64,120),(-86,132),(-77,141),(-80,133),(-58,124))
        L(1.5,edge,(-50,82),(-61,118),(-88,131),(-99,130),(-106,136))
        L(1,o,(-72,128),(-66,142),(-61,144),(-69,127))
        # waist
        P(deep,(-51,104),(35,89),(31,195),(-32,177),(-48,199),(-33,149))
        for i in range(3):L(2.1,(76,49,32),(-38,151+i*6),(-9,163+i*5),(24,159+i*5))
        O(-26,164,6,o,1)
        # embroidered windblown mantle
        P(wine,(-34,55),(-48,67),(-49,99),(-34,117),(-23,129),(-31,122),(-13,165),(1,201),(39,248),(19,237),(73,288),(108,306),(125,319),(116,306),(153,318),(197,343),(172,320),(146,297),(209,312),(244,328),(231,313),(184,284),(119,264),(66,216),(14,72))
        P((89,15,12),(-40,62),(16,48),(51,69),(86,106),(132,119),(173,139),(203,145),(238,142),(275,151),(244,150),(230,160),(272,164),(299,182),(260,172),(212,190),(137,146),(191,182),(251,195),(302,225),(256,214),(219,218),(180,205),(208,220),(277,244),(245,242),(282,267),(325,270),(284,280),(246,272),(272,296),(213,269),(135,230),(194,280),(130,258),(103,242),(55,206))
        P(red,(-34,63),(4,46),(52,69),(98,110),(160,132),(195,147),(239,145),(195,155),(177,153),(226,169),(167,157),(106,134),(160,171),(69,128),(35,96))
        P((166,41,17),(-51,78),(-44,60),(-11,47),(24,59),(75,96),(97,121),(70,103),(45,96),(20,80),(29,102),(-7,76),(-41,68))
        P((193,48,19),(-9,58),(23,56),(71,90),(91,108),(151,130),(175,143),(135,129),(94,119),(61,98),(24,79))
        P((64,13,12),(6,65),(59,105),(87,150),(158,186),(189,216),(144,196),(103,178),(81,160),(141,256),(198,290),(115,266),(54,221),(37,190),(-8,123))
        P((111,21,14),(21,101),(43,123),(94,199),(174,272),(116,237),(89,208),(45,183))
        P((47,13,16),(-46,63),(-37,95),(-19,136),(-7,170),(23,212),(82,265),(173,312),(143,274),(97,253),(61,212),(22,96),(-9,77))
        P((29,14,17),(-34,68),(6,97),(26,166),(70,224),(22,182),(51,219),(84,265),(16,217),(-6,177),(-22,107))
        P((72,19,17),(-12,83),(32,122),(73,201),(43,162),(26,151))
        P(red,(96,159),(139,181),(175,191),(223,219),(264,233),(214,228),(178,203),(152,204))
        for i in range(27):
            k=u(64,188);j=u(126,262);f=u(39,143)
            if (j-126)/(k-52)>2.1:continue
            L(u(.35,1.8),p([wine,red,(149,34,13),(65,13,12)]),(k,j),(k+f*.45,j+f*.24),(k+f*.77,j+f*.29),(k+f,j+f*.39))
        P((155,33,15),(82,106),(171,125),(218,108),(259,118),(221,116),(179,131),(150,133))
        P((149,26,11),(178,182),(247,199),(290,184),(328,195),(294,190),(247,207))
        # hood
        P(black,(-36,53),(-24,34),(-27,26),(-24,13),(-15,4),(-3,0),(10,2),(18,10),(24,32),(34,46),(25,63),(12,75),(-17,73))
        P((66,20,17),(-33,49),(-27,36),(-28,21),(-20,7),(-4,0),(12,5),(19,13),(25,39),(32,47),(13,39),(-7,49),(-23,48))
        P((139,34,17),(-31,40),(-25,17),(-18,7),(-3,1),(10,4),(-9,8),(-18,17),(-21,36),(-14,43))
        P((31,14,16),(-26,47),(-10,37),(-1,19),(10,14),(1,25),(-4,38),(18,24),(10,43),(29,41),(17,61),(-21,55))
        P((118,25,14),(-48,59),(-34,43),(-8,48),(14,42),(34,47),(71,81),(30,65),(17,66),(3,72),(-29,62))
        P(wine,(-35,50),(-10,52),(24,46),(5,59),(44,63),(22,68),(-5,65))
        L(2,edge,(-33,47),(-27,31),(-25,15),(-17,5),(-3,1),(8,2))
        L(1.5,edge,(-51,80),(-47,62),(-33,44),(-16,47))
        L(1.4,o,(-46,63),(-25,67),(-2,79),(22,71),(52,79))
        L(1,(115,55,25),(-42,66),(-25,70),(-2,83),(22,75),(52,84))
        # bell crest on her back
        L(1.7,o,(-1,79),(3,88))
        O(7,102,13,o,1.2)
        O(7,102,10,(105,59,26),1)
        L(1.4,o,(4,90),(3,109),(15,105),(6,92))
        L(1,o,(11,115),(17,133),(16,120),(23,127),(13,114))
        # lantern
        L(2,black,(-101,144),(-110,174),(-90,174),(-98,146))
        O(-99,171,4,black,2)
        P(black,(-119,185),(-99,169),(-79,185),(-84,188),(-87,217),(-82,222),(-99,232),(-116,222),(-111,217),(-114,187))
        P((249,143,38),(-111,187),(-88,187),(-90,216),(-107,216))
        P((255,246,135),(-105,210),(-99,190),(-93,213))
        for i in [-106,-94]:
            L(2,black,(i,185),(i,218))
        L(2,black,(-99,231),(-99,243))
        O(-99,244,2,black)
        L(1.1,edge,(-112,193),(-115,186),(-119,184),(-102,172))
        # hand-painted texture inside silhouette
        pic=warp(g.astype('f'),(fine*.38+grain*.19)*s,(fine*.36+grain*.18)*s)
        mask=clip(pic[:,:,0]*.25)
        pic=pic*t(1+(fine*.067+grain*.074+rock*.047+smoke*.076))+t(fine*1.8+grain*1.7)
        im=mix(im,pic,mask)
        g=blank()
        lamp(a-99*s,z+202*s,24*s)
        sparks(35,a-179*s,a-55*s,z+148*s,z+258*s,1.4)
    hero(1444,508,1.01)
    # grade and vignette
    im*=t(clip((y+530)/730)*clip((1260-y)/331)*(.17+.83*clip((x-200)/889)))
    im+=b([2,3,5])
    im+=t(grain*2.1+fine*.9)
    save('scene'+str(scene),im)

