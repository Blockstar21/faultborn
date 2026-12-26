"""Bakes the surfaces from noise. Everything is made from scratch. Run: python3 tools/bake_textures.py [names]"""
import numpy as np, os
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets')
rng=np.random.default_rng(23)
class K:
    def __init__(s,N):
        s.N=N; s.fx=np.fft.fftfreq(N)[:,None]*N; s.fy=np.fft.fftfreq(N)[None,:]*N; s.Y,s.X=np.mgrid[0:N,0:N].astype(float)
    def spec(s,beta,lo=1,hi=1e9,ax=1,ay=1,seed=None):
        r=np.sqrt((s.fx*ax)**2+(s.fy*ay)**2); r[0,0]=1; g=rng if seed is None else np.random.default_rng(seed)
        f=np.fft.fft2(g.standard_normal((s.N,s.N)))*r**(-beta/2)*((r>=lo)&(r<=hi)); n=np.real(np.fft.ifft2(f)); n-=n.mean(); n/=n.std(); return n
    def n01(s,*a,**k): return np.clip(s.spec(*a,**k)*.18+.5,0,1)
    def blur(s,a,sg): g=np.exp(-2*(np.pi*sg/s.N)**2*(s.fx**2+s.fy**2)); return np.real(np.fft.ifft2(np.fft.fft2(a)*g))
    def worley(s,k,jit=1.,seed=0,warp=0,band=40):
        N=s.N; r=np.random.default_rng(seed); gx,gy=np.meshgrid(np.arange(k),np.arange(k),indexing='ij'); px=gx+.5+(r.random((k,k))-.5)*jit; py=gy+.5+(r.random((k,k))-.5)*jit; idv=r.random((k,k)); size=r.random((k,k))
        wy=s.spec(2.4,1,band,seed=seed+1)*warp if warp else 0; wx=s.spec(2.4,1,band,seed=seed+2)*warp if warp else 0
        cx=(s.Y/N*k+wy)%k; cy=(s.X/N*k+wx)%k; ix=cx.astype(int); iy=cy.astype(int); d1=np.full((N,N),9.); d2=d1.copy(); ids=np.zeros((N,N)); sz=ids.copy()
        for a in(-1,0,1):
            for b in(-1,0,1):
                jx=(ix+a)%k; jy=(iy+b)%k; d=np.hypot(px[jx,jy]+(ix+a-jx)-cx,py[jx,jy]+(iy+b-jy)-cy); m=d<d1; d2=np.where(m,d1,np.minimum(d2,d)); ids=np.where(m,idv[jx,jy],ids); sz=np.where(m,size[jx,jy],sz); d1=np.where(m,d,d1)
        return d1,d2,ids,sz
    def facets(s,ky,kx,seed,warp=.25,band=30): # broken rock: every cell a face with its own tilt. gives height, distance to the nearest crack, a number per face
        N=s.N; r=np.random.default_rng(seed); gy,gx=np.meshgrid(np.arange(ky),np.arange(kx),indexing='ij'); py=gy+.5+(r.random((ky,kx))-.5)*.95; px=gx+.5+(r.random((ky,kx))-.5)*.95; idv=r.random((ky,kx)); ty=r.normal(size=(ky,kx)); tx=r.normal(size=(ky,kx))
        cy=(s.Y/N*ky+s.spec(2.6,1,band,seed=seed+1)*warp)%ky; cx=(s.X/N*kx+s.spec(2.6,1,band,seed=seed+2)*warp)%kx; iy=cy.astype(int); ix=cx.astype(int); d1=np.full((N,N),9.); d2=d1.copy(); I=np.zeros((N,N)); H=I.copy()
        for a in(-1,0,1):
            for b in(-1,0,1):
                jy=(iy+a)%ky; jx=(ix+b)%kx; vy=cy-(py[jy,jx]+(iy+a-jy)); vx=cx-(px[jy,jx]+(ix+b-jx)); d=np.hypot(vx,vy); m=d<d1; d2=np.where(m,d1,np.minimum(d2,d)); I=np.where(m,idv[jy,jx],I); H=np.where(m,vy*ty[jy,jx]+vx*tx[jy,jx]*.7+idv[jy,jx]*1.6,H); d1=np.where(m,d,d1)
        return H,d2-d1,I
    def save(s,name,c,h,rough,k,q=86):
        gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; l=np.sqrt(gx*gx+gy*gy+1); ro=np.clip(np.broadcast_to(rough,(s.N,s.N)),0,1)
        n=np.stack([-gx/l*.5+.5,gy/l*.5+.5,ro],-1)
        Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8)).save(f'{out}/{name}.jpg',quality=q); Image.fromarray((n*255).astype(np.uint8)).save(f'{out}/{name}_n.jpg',quality=q)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
col=lambda *c:np.array(c,float)[None,None,:]/255
mix=lambda a,b,t:a*(1-t[...,None])+b*t[...,None]

import sys
from PIL import ImageDraw, ImageFilter
def crack(k,cells,seed,w=.02,warp=.12,mask=.5):
    a,b,_,_=k.worley(cells,1,seed,warp); return ss(w,0,b-a)*ss(mask,mask+.18,k.n01(2.2,1,30,seed=seed+9))
def cliff(): # beds of slate, broken into faces, stained by water and iron, lichen where it is dry
    k=K(1024); w=k.n01(2.8,1,9,.5,1.3,seed=1)-.5; w2=k.n01(1.7,6,90,.5,1.5,seed=2)-.5; R=np.random.default_rng(8); y=k.Y/1024*9+w*2.4+w2*.35; ib=np.floor(y).astype(int); fr=y-ib; off=R.random(9)[ib%9]; cut=R.random(9)[(ib*5)%9]
    step=off*2.4+ss(0,.16,fr)*ss(1.,.80,fr)*1.2-fr*(.8+cut); H1,e1,i1=k.facets(9,5,21,.10,7); H2,e2,i2=k.facets(24,11,33,.12,14); H3,e3,i3=k.facets(70,30,45,.14,30); f=k.n01(1.2,20,seed=3)-.5; m=k.n01(1.8,6,120,.6,1.3,seed=4)-.5
    c1=ss(.05,.0,e1)*ss(.30,.60,k.n01(2.,2,30,seed=13)); c2=ss(.07,.0,e2)*ss(.45,.70,k.n01(2.,2,30,seed=12)); h=step*2.0+H1*3.0+H2*1.15+H3*.36+m*3.2+f*1.6-c1*2.4-c2*1.2; cav=h-k.blur(h,9); wide=h-k.blur(h,40); st=k.n01(2.2,2,40,1.4,.35,seed=6); li=k.n01(1.5,10,200,seed=7)
    c=mix(col(96,97,104),col(150,146,142),np.clip(.34+off*.30+i1*.22+i2*.14+f*.5+m*.4,0,1)); c=mix(c,col(148,116,86),ss(.55,.80,st)*.55); c=mix(c,col(58,60,66),ss(.42,.22,st)*.45); c=mix(c,col(178,180,158),ss(.66,.76,li)*ss(-.5,1.5,wide)*.5); c*=np.clip(.86+cav*.085+wide*.030,.34,1.35)[...,None]*(1-.30*np.maximum(c1,c2*.8))[...,None]*(.90+.24*(k.n01(.6,80,seed=15)))[...,None]
    k.save('cliff',c,h,np.clip(.80-.10*off+.12*f+.10*(cav<0),0,1),.95)
def pebble(): # river stones, worn flat, half sunk in silt and grit
    k=K(1024); f=k.n01(1.,30,seed=3); G=k.n01(2.2,2,60,seed=5); grit=k.n01(.5,120,seed=6); c=mix(col(74,64,52),col(112,100,82),np.clip(G*.8+f*.5-.15,0,1))*(.74+.5*grit[...,None]); h=G*5+f*1.3+grit*1.1; ro=np.full((1024,1024),.93)-.10*G
    tones=np.array([[104,104,106],[128,122,114],[92,96,100],[140,128,110],[112,102,94],[84,86,88],[150,144,134],[108,112,108]],float)/255
    for kk,sd,th,rr,wp in((74,1,.42,.40,.10),(40,2,.46,.44,.13),(21,6,.60,.47,.15),(11,9,.78,.48,.14)):
        d,_,i,z=k.worley(kk,.75,sd,wp,kk*1.6); r=rr*(.66+.42*z); on=i>th; q=np.clip(d/r,0,1); dome=np.power(np.clip(1-q**2.6,0,1),.55); H=(dome*(1024/kk)*.085+2.2*(z-.35))*on+np.where(on,0,-9); t=tones[(z*997).astype(int)%8]*(.86+.34*k.n01(1.7,8,140,1.2,.8,seed=sd+40)[...,None])*(.90+.2*f[...,None]); H=H+G*3.2; top=on&(d<r)&(H>h-.3); edge=ss(1.0,.72,q); c=np.where(top[...,None],t*(.50+.50*edge[...,None]),c*(1-.42*(ss(r*1.28,r,d)*on)[...,None])); h=np.where(top,H+f*.5,h); ro=np.where(top,.60+.22*z,ro)
    k.save('pebble',c,h,ro,1.05)
def floor(): # forest floor: dark soil, needles, small leaves and twigs
    k=K(1024); S=2; W=1024*S; G=k.n01(2.4,seed=1); f=k.n01(1.0,30,seed=3); base=mix(col(58,46,34),col(96,78,56),np.clip(G*.8+f*.4-.2,0,1)); im=Image.fromarray((np.clip(base,0,1)*255).astype(np.uint8)).resize((W,W)); hm=Image.new('F',(W,W),0); d=ImageDraw.Draw(im); g=ImageDraw.Draw(hm); R=np.random.default_rng(4)
    def L(x,y,a,l,w,c,z):
        for ox in(-W,0,W):
            for oy in(-W,0,W):
                X,Y=x+ox,y+oy
                if -l<X<W+l and -l<Y<W+l: p=[(X,Y),(X+np.cos(a)*l,Y+np.sin(a)*l)]; d.line(p,fill=c,width=w); g.line(p,fill=z,width=w)
    def leaf(x,y,a,l,w,c,z):
        for ox in(-W,0,W):
            for oy in(-W,0,W):
                X,Y=x+ox,y+oy
                if -l<X<W+l and -l<Y<W+l:
                    P=[(X+np.cos(a)*l*t-np.sin(a)*w*s*np.sin(np.pi*t**.8),Y+np.sin(a)*l*t+np.cos(a)*w*s*np.sin(np.pi*t**.8)) for s,ts in((1,np.linspace(0,1,8)),(-1,np.linspace(1,0,8))) for t in ts]; d.polygon(P,fill=c); g.polygon(P,fill=z); d.line([(X,Y),(X+np.cos(a)*l,Y+np.sin(a)*l)],fill=tuple(int(q*.7) for q in c),width=2)
    for i in range(9000): q=.45+R.random()*.7; t=R.random(); c=tuple(int(v*q) for v in((126,88,50) if t<.55 else (92,70,44) if t<.85 else (104,100,58))); L(R.random()*W,R.random()*W,R.random()*6.28,(22+R.random()*30)*S*.5,int(1+R.random()*2)*S//2+1,c,i/9000*1.6)
    for i in range(420): q=.6+R.random()*.6; c=[(150,96,44),(124,72,36),(140,118,58),(96,74,44)][R.integers(4)]; leaf(R.random()*W,R.random()*W,R.random()*6.28,(26+R.random()*26)*S,(7+R.random()*7)*S,tuple(int(v*q) for v in c),1.6+R.random()*1.4)
    for i in range(70): L(R.random()*W,R.random()*W,R.random()*6.28,(40+R.random()*90)*S,int(3+R.random()*3)*S,(66,52,40),3.2)
    a=np.array(im.resize((1024,1024),Image.LANCZOS)).astype(float)/255; h=np.array(hm.resize((1024,1024),Image.BILINEAR)); a*=(.72+.4*k.blur(h,3)/3)[...,None]*(.75+.4*G)[...,None]; k.save('floor',a,k.blur(h,.8)*1.1+f*.5+G*2,.94,1.6)
def moss(): # star moss from above: thousands of small sprigs of pointed leaves, packed on low cushions, a few dry or dark
    from PIL import ImageDraw
    N=1024; S=2; k=K(N); R=np.random.default_rng(71); G=k.n01(2.4,seed=1); f=k.n01(1.0,40,seed=3); d,d2,i,z=k.worley(9,1.,3,.35); cu=np.clip(1-d*d*1.5,0,1)*(.6+.4*z); dry=k.n01(2.2,2,40,seed=21); dk=k.n01(2.0,3,40,seed=6)
    ci=Image.new('RGB',(N*S,N*S),(46,60,24)); hi=Image.new('L',(N*S,N*S),0); dc=ImageDraw.Draw(ci); dh=ImageDraw.Draw(hi); n=26000
    for q in range(n):
        y,x=R.random(2)*N; iy,ix=int(y),int(x); t=q/n; r=(6.5+5.5*R.random())*(.80+.45*cu[iy,ix]); L=R.integers(6,9); a0=R.random()*6.28; g=.26+.42*t+.30*cu[iy,ix]+.10*(R.random()-.5); base=np.array([44,66,20])*(1-g)+np.array([112,142,54])*g; base=base*(1-dry_(dry[iy,ix]))+np.array([140,118,62])*(.45+.6*g)*dry_(dry[iy,ix]); base=base*(1-.45*dry_(dk[iy,ix]))+np.array([28,62,34])*(.5+.6*g)*.45*dry_(dk[iy,ix]); hv=int(40+150*t+50*cu[iy,ix])
        for ox in ([0]+([N] if x<14 else [])+([-N] if x>N-14 else [])):
            for oy in ([0]+([N] if y<14 else [])+([-N] if y>N-14 else [])):
                X=(x+ox)*S; Y=(y+oy)*S
                for l in range(L):
                    A=a0+l*6.283/L+.25*np.sin(l*9.1+q); rr=r*S*(.78+.22*np.sin(l*5.3+q*1.7)); w=rr*.17; c,sn=np.cos(A),np.sin(A); sh=.80+.30*(c*.5-sn*.7); P=[(X,Y),(X+c*rr*.45-sn*w,Y+sn*rr*.45+c*w),(X+c*rr,Y+sn*rr),(X+c*rr*.45+sn*w,Y+sn*rr*.45-c*w)]; dc.polygon(P,fill=tuple(int(v) for v in np.clip(base*sh,0,255))); dh.polygon(P,fill=max(0,hv-int(12*(1+np.sin(l*3.)))))
                e=r*S*.17; dc.ellipse([X-e,Y-e,X+e,Y+e],fill=tuple(int(v) for v in np.clip(base*1.30+8,0,255))); dh.ellipse([X-e,Y-e,X+e,Y+e],fill=min(255,hv+22))
    c=np.asarray(ci.resize((N,N),Image.LANCZOS)).astype(float)/255; h=np.asarray(hi.resize((N,N),Image.LANCZOS)).astype(float)/255; oc=np.clip(.80+(h-k.blur(h,5))*1.1,.50,1.12); c=c*oc[...,None]*(.80+.42*cu+.16*(f-.5))[...,None]; k.save('moss',c,h*5.5+cu*7+G*2,.95,1.15,q=84)
dry_=lambda v:float(np.clip((v-.60)/.16,0,1))
def ashlar(): # hand-cut stone laid in uneven courses: tight sandy joints, chisel marks, broken corners, soot and lichen
    N=1024; k=K(N); R=np.random.default_rng(17); wv=lambda sd,a: (k.n01(2.4,2,24,seed=sd)-.5)*a; Y=(k.Y/N+wv(2,.012))%1; X=(k.X/N+wv(3,.012))%1; ys=[0,.155,.285,.470,.590,.785,.905,1.0]; ey=np.full((N,N),9.); ex=ey.copy(); T=np.zeros((N,N)); T2=T.copy(); A=T.copy(); FX=T.copy(); FY=T.copy()
    for r in range(len(ys)-1):
        h=ys[r+1]-ys[r]; n=max(3,int(round(1/(h*R.uniform(1.75,2.2))))); w=R.uniform(.62,1.45,n); e=np.concatenate([[0],np.cumsum(w/w.sum())]); o=R.random(); x=(X+o)%1; ro=(Y>=ys[r])&(Y<ys[r+1])
        for q in range(n): m=ro&(x>=e[q])&(x<e[q+1]); ex=np.where(m,np.minimum(x-e[q],e[q+1]-x),ex); ey=np.where(m,np.minimum(Y-ys[r],ys[r+1]-Y),ey); T=np.where(m,R.random(),T); T2=np.where(m,R.random(),T2); A=np.where(m,R.uniform(-.9,.9),A); FX=np.where(m,(x-e[q])/(e[q+1]-e[q])-.5,FX); FY=np.where(m,(Y-ys[r])/h-.5,FY)
    chip=np.clip(k.n01(1.9,4,60,seed=12)-.56,0,1)*.16; jag=(k.n01(1.5,14,220,seed=6)-.5)*.0075; q=.020; cor=np.hypot(np.clip(q-ex,0,q),np.clip(q-ey,0,q)); d=np.where((ex<q)&(ey<q),q-cor,np.minimum(ex,ey))+jag-chip*np.exp(-np.minimum(ex,ey)/.022); b=ss(.0022,.0068,d); rim=np.exp(-np.clip(d-.003,0,1)/.010)*b
    f=k.n01(1.1,24,seed=7); m=k.n01(1.8,5,90,seed=8); G=k.n01(2.4,seed=9); u=(k.X*np.cos(A)+k.Y*np.sin(A))*.30+(k.n01(2.,4,40,seed=31)-.5)*9; tool=np.clip(np.sin(u)*.5+.5,0,1)**3*ss(.38,.62,k.n01(1.8,3,40,seed=32))*b; pit=np.clip(k.blur((k.spec(0,seed=6)>2.6)*1.,1.3)*8,0,1); bed=k.n01(1.7,6,140,ax=.35,ay=1.6,seed=33)
    d1,d2,li,lz=k.worley(15,.9,41,.10,60); lr=(.10+.34*lz**2)*(.75+.5*k.n01(1.6,10,120,seed=42)); lic=ss(lr,lr*.72,d1)*(li>.70)*b; lic*=.55+.45*ss(.25,.9,d1/np.maximum(lr,.01)); d3,_,l2,z2=k.worley(26,.9,52,.08,60); lic2=ss(.26*z2+.05,.18*z2+.03,d3)*(l2>.86)*b
    c=mix(col(112,106,100),col(190,178,156),np.clip(T*.80+f*.22,0,1)); c=mix(c,col(170,132,98),((T2>.74)*.55)); c=mix(c,col(96,100,108),((T2<.20)*.32)); c=c*(.70+.34*m+.18*(bed-.5))[...,None]; c=c*(1-.16*tool+.10*rim)[...,None]; c=c*(1-.20*ss(.1,.5,FY))[...,None]
    jc=mix(col(66,60,52),col(118,106,88),f)*(.62+.5*m[...,None]); c=mix(jc,c,b); c=mix(c,col(190,192,170),lic*.48); c=mix(c,col(196,150,62),lic2*.42); run=ss(.54,.74,k.n01(2.4,2,26,ax=1.6,ay=.30,seed=44)); c*=(1-.35*pit)[...,None]*(.80+.30*G)[...,None]*(1-.15*run)[...,None]
    k.save('ashlar',c,b*2.3+m*1.0+f*.45+T*.8*b-pit*.8-tool*.55-(FX*(T-.5)+FY*(T2-.5))*b*1.6+lic*.25,.88-.08*T+.05*f,2.0)
def pave(): # split slate, many sizes, worn hollow by feet: stepped layers on each face, chipped rims, cracks, grit and moss between
    N=1024; k=K(N); d,d2,i,z=k.worley(7,.80,14,.055); e=d2-d; jag=(k.n01(1.7,10,220,seed=6)-.5)*.045-np.clip(k.n01(1.9,5,60,seed=22)-.57,0,1)*.45*np.exp(-e/.10); b=ss(.030,.085,e+jag); rim=np.exp(-np.clip(e+jag-.05,0,1)/.055)*b; f=k.n01(1.1,24,seed=7); m=k.n01(1.8,5,90,seed=8); G=k.n01(2.4,seed=9); fr=(z*7.31)%1; fr2=(i*5.77)%1
    lay=(k.n01(2.1,3,70,seed=61)+(i-.5)*.5)*2.3; sf=lay-np.floor(lay); step=np.floor(lay)+ss(0,.10,sf); edge=np.exp(-sf/.05)*b*ss(.40,.62,k.n01(2.,2,20,seed=62)); cr=np.maximum(crack(k,5,44,.012,.15,.56),crack(k,9,47,.008,.20,.62)*.7); pit=np.clip(k.blur((k.spec(0,seed=6)>2.8)*1.,1.2)*8,0,1); gr=k.n01(.4,120,480,seed=63)
    c=mix(col(92,94,98),col(178,170,156),np.clip(i*.75+f*.26,0,1)); c=mix(c,col(150,118,92),(fr>.76)*.42); c=mix(c,col(84,98,104),(fr2<.24)*.40); c=c*(.74+.32*m+.16*(sf-.5)*b+.14*(gr-.5))[...,None]; c=c*(1+.20*rim-.20*edge-.20*pit)[...,None]
    d3,_,l3,z3=k.worley(17,.9,41,.10,60); lr=.10+.30*z3**2; c=mix(c,col(186,190,168),ss(lr,lr*.7,d3)*(l3>.76)*b*.42)
    d4,_,i4,_=k.worley(90,1.,81); gt=mix(col(58,52,44),col(140,130,114),i4)*(.45+.75*np.clip(1-d4*1.3,0,1))[...,None]; mossy=mix(col(48,64,24),col(118,132,54),np.clip(k.n01(.7,60,400,seed=82)*1.2-.2,0,1))*(.62+.6*f)[...,None]; ml=ss(.36,.56,k.n01(2.,3,50,seed=12)); jc=mix(gt,mossy,ml); c=mix(jc,c,b*(1-.75*cr)); spill=ss(.62,.74,k.n01(1.9,4,120,seed=12)*.62+(1-ss(.05,.34,e))*.36)*b; c=mix(c,mossy*1.05,spill*.85); c*=(.80+.30*G)[...,None]
    k.save('pave',c,b*2.6+m*.8+f*.35+z*.8*b-cr*1.5+step*.55*b+gr*.22+(1-b)*(np.clip(1-d4*1.3,0,1)*.9+ml*.6)+spill*.7-pit*.6,.82-.18*G*b*(1-spill),2.0)
def bark(): # old fir: long plates split by deep crooked furrows, each plate flaking in thin layers, lichen on the high faces
    k=K(1024); H,e,I=k.facets(6,15,3,.32,14); H2,e2,I2=k.facets(17,30,11,.34,24); f=k.n01(1.2,18,ax=.35,ay=1.4,seed=2); fi=k.n01(.9,60,400,seed=31,ax=.3,ay=1.6); w=k.n01(2.2,2,40,seed=8); jag=(k.n01(1.1,30,300,seed=14)-.5)*.055; pl=ss(.03,.17+.07*w,e+jag); pl2=ss(.0,.10,e2+jag*.7); lay=(k.n01(1.9,4,80,seed=51,ax=.6,ay=1.2)+I*.6)*4.2; sf=lay-np.floor(lay); st=np.floor(lay)+ss(0,.14,sf); edge=np.exp(-sf/.07)*pl; dome=np.clip(e*1.5,0,1)**.6
    h=pl*5.0+dome*2.2+pl2*.9*pl+I*1.4+I2*.4+st*.75*pl+f*.8+fi*.55
    c=mix(col(26,18,15),col(118,102,88),np.clip(pl*(.34+.26*I+.16*I2+.20*f+.16*fi),0,1)); c=mix(c,col(128,72,46),np.clip(edge*.55+(1-pl)*ss(.45,.7,w)*.30,0,.7)); c=c*(1+.22*np.exp(-np.abs(sf-.22)/.05)*pl-.30*edge)[...,None]
    d,_,l,z=k.worley(21,1.,43,.12,60); lr=.08+.30*z**2; c=mix(c,mix(col(150,156,140),col(122,140,108),l),ss(lr,lr*.6,d+(fi-.5)*.12)*(l>.55)*pl*.55); c=mix(c,col(78,94,40),ss(.60,.78,k.n01(2.,2,60,seed=5))*.45*(.5+.5*(1-dome)))
    c=c*(.70+.30*pl2)[...,None]; k.save('bark',c,h,.93-.08*(1-pl),1.7,q=86)
def caustic(): # light through moving water: bright thin lines
    k=K(512); out_=np.zeros((512,512,3))
    for ch,(sd,n) in enumerate(((3,6),(8,7),(15,9))): d,d2,_,_=k.worley(n,1.,sd,.30,7); e=d2-d; out_[...,ch]=np.clip(np.exp(-e*8.)*.75+np.exp(-e*26)*.7-.08,0,1)
    Image.fromarray((np.clip(out_,0,1)*255).astype(np.uint8)).save(f'{out}/caustic.jpg',quality=88)
def noise(): # four soft noises, for mist, foam and flicker
    k=K(256); Image.fromarray((np.stack([k.n01(2.6,1,40,seed=1),k.n01(2.2,2,60,seed=2),k.n01(1.6,6,90,seed=3)],-1)*255).astype(np.uint8)).save(f'{out}/noise.jpg',quality=92)
def plants(): # atlas 1024: fir bough | fern frond / grass and reeds | ivy and heather
    S=2; W=1024*S; im=Image.new('RGBA',(W,W),(0,0,0,0)); d=ImageDraw.Draw(im); R=np.random.default_rng(9)
    def leaf(x,y,a,L,w,c,vein=True,pw=.8):
        pts=[]; n=9
        for sgn in(1,-1):
            for i in range(n+1): t=i/n if sgn>0 else 1-i/n; v=sgn*w*np.sin(np.pi*t**pw)*(1-.15*t); pts.append((x+np.cos(a)*L*t-np.sin(a)*v,y+np.sin(a)*L*t+np.cos(a)*v))
        d.polygon(pts,fill=(*[int(max(0,min(255,q))) for q in c],255))
        if vein: d.line([(x,y),(x+np.cos(a)*L*.92,y+np.sin(a)*L*.92)],fill=(*[int(min(255,q*1.25+12)) for q in c],255),width=max(1,int(w*.13)))
    C=lambda b,j=.28:np.array(b)*(1-j/2+R.random()*j)
    # fir bough: stem from the bottom middle, twigs either side, needles all along
    def needles(P,dep,nl0,dens=2):
        n=len(P)
        for i,(px,py) in enumerate(P):
            t=i/max(1,n-1); a=np.arctan2(P[min(i+1,n-1)][1]-P[max(i-1,0)][1],P[min(i+1,n-1)][0]-P[max(i-1,0)][0]); nl=nl0*(.75+.5*R.random())*S*(1-.5*t**4)
            for q in(1,-1):
                for _ in range(dens): aa=a+q*(.35+R.random()*.75); c=C([(44,66,40),(56,82,44),(70,98,48),(98,122,56),(44,64,48)][R.integers(5)],.35)*dep*(.82+.45*t+.25*R.random()); d.line([(px,py),(px+np.cos(aa)*nl,py+np.sin(aa)*nl)],fill=(*[int(np.clip(q2,0,255)) for q2 in c],255),width=int((1.3+R.random()*.8)*S))
    def twig(x,y,a,L,dep,sub=True):
        n=max(3,int(L/(2.6*S))); P=[]; b=(R.random()-.5)*.9; px,py=x,y
        for i in range(n+1): P.append((px,py)); aa=a+b*(i/n)+(R.random()-.5)*.16; px+=np.cos(aa)*L/n; py+=np.sin(aa)*L/n
        if sub:
            for q in(1,-1):
                for u in np.arange(.16+R.random()*.1,.88,.20+R.random()*.07):
                    j=int(u*n); twig(*P[j],a+b*u+q*(.62+R.random()*.35),L*(.46-.32*u)*(.7+.6*R.random()),dep*(.86+.2*R.random()),False)
        d.line(P,fill=(82,64,46,255),width=int((2.6 if sub else 1.6)*S)); needles(P,dep,9 if sub else 8,2)
    x0,y0=256*S,508*S; SP=[(x0+np.sin(t*2.4)*13*S+np.sin(t*9)*3*S,y0-t*462*S) for t in np.linspace(0,1,60)]
    order=[]; 
    for s in(1,-1):
        t=.05
        while t<.97: order.append((t,s)); t+=.062+R.random()*.052
    for t,s in sorted(order):
        x,y=SP[int(t*59)]; L=(178*np.sin(np.pi*(.20+.70*t))**.9*(.46+.84*R.random())+12)*S; twig(x,y,-np.pi/2+s*(1.02-.46*t+(R.random()-.5)*.28),L,.70+.42*t+(R.random()-.5)*.2)
    needles(SP,.85,10,2); d.line(SP,fill=(84,64,46,255),width=int(4.4*S)); twig(*SP[-1],-np.pi/2,26*S,1.15,False)
    # fern frond: widest a third of the way up, each leaflet long, pointed and lobed, paler toward the tip, a curl at the end
    fx=lambda t:(768+np.sin(t*2.2)*13+16*t**6)*S; fyy=lambda t:(507-478*t)*S; Q=lambda c:(*[int(np.clip(q,0,255)) for q in c],255)
    for i in range(23):
        t=.055+.93*(i/22)**.94; x,y=fx(t),fyy(t); L=180*S*(min(1,(t/.30)**.62)*(1-max(0,(t-.30)/.70)**1.25)*.97+.025)*(.94+.12*R.random())
        for s_ in(1,-1):
            a0=-np.pi/2+s_*(1.40-.55*t); cv=-s_*(.30+.25*R.random()); base=np.array((66,104,40))*(.74+.46*t)*(.90+.2*R.random()); wd=L*.118+1.6*S; n=max(5,int(L/(6.6*S))); pt=[(x,y,a0)]
            for q in range(n): px,py,aa=pt[-1]; aa=a0+cv*((q+1)/n); pt.append((px+np.cos(aa)*L/n,py+np.sin(aa)*L/n,aa))
            for q in range(n):
                u=q/n; px,py,aa=pt[q]; ll=wd*(1-u**2.2)*(.92+.16*R.random())+1.0*S
                for z in(1,-1):
                    b2=aa+z*(1.12-.35*u); sh=1.10 if z*s_<0 else .84; leaf(px,py,b2,ll*1.12,3.5*S*(1-.45*u),C(base*sh*(.92+.18*u),.12),False,.62)
            d.line([(q[0],q[1]) for q in pt],fill=Q(base*1.32+14),width=max(2,int(1.3*S)))
    d.line([(fx(t),fyy(t)) for t in np.linspace(0,1,40)],fill=(122,104,58,255),width=int(3.0*S)); d.line([(fx(t)-S,fyy(t)) for t in np.linspace(0,.97,40)],fill=(168,150,92,255),width=int(1.0*S))
    # grass: a tuft drawn tight at the root, blades folded along the middle, dry at the tips, a few in seed
    for i in range(170):
        f=i/170; r0=(R.random()-.5); x=(256+r0*96)*S; y=1023*S; seed=i>150; L=(170+R.random()*270+(110 if seed else 0))*S; lean=r0*1.55+(R.random()-.5)*.55; w=(1.0 if seed else 2.5+R.random()*2.6)*S; dr=.10+.22*R.random(); T_=np.linspace(0,1,15); P=[(x+lean*L*.50*t**1.9,y-L*t*(1-.12*abs(lean)*t-dr*t**3)) for t in T_]
        P=[(min(max(p[0],3*S),509*S),max(p[1],516*S)) for p in P]; g0=np.array([(74,104,42),(94,120,52),(112,124,62),(62,92,42)][R.integers(4)])*(.86+.28*R.random()); tip=np.array([(150,142,78),(128,140,72),(166,146,88)][R.integers(3)])
        for j in range(14):
            t=T_[j]; k0=(.34+.66*min(1,t*2.6))*(.70+.45*f); c=(g0*(1-t**2.2)+tip*t**2.2)*k0; wa=w*(1-(t)**1.8)*(.62+.38*min(1,t*5)); wb=w*(1-(T_[j+1])**1.8)*(.62+.38*min(1,T_[j+1]*5)); (ax,ay),(bx,by)=P[j],P[j+1]
            d.polygon([(ax-wa,ay),(ax,ay),(bx,by),(bx-wb,by)],fill=Q(c*1.18)); d.polygon([(ax,ay),(ax+wa,ay),(bx+wb,by),(bx,by)],fill=Q(c*.80))
        if seed:
            for j in range(26):
                t=.66+.34*j/26; k=min(13,int(t*14)); u=t*14-k; px=P[k][0]*(1-u)+P[k+1][0]*u; py=P[k][1]*(1-u)+P[k+1][1]*u; aa=np.arctan2(P[k+1][1]-P[k][1],P[k+1][0]-P[k][0]); leaf(px,py,aa+(1 if j%2 else -1)*(.42+.2*R.random()),(9-5*(t-.66)/.34)*S,1.9*S,C((178,156,98),.25),False)
    # ivy: stems fan up from one root and hang at the tips; lobed leaves overlap along them, paler where they are young
    def lobed(x,y,a,L,c,dep):
        pts=[]; rad=[.34,.62,.50,.86,.58,1.06,.58,.86,.50,.62,.34]; an=[-2.55,-1.75,-1.35,-.98,-.52,0,.52,.98,1.35,1.75,2.55]
        for r_,q in zip(rad,an): r_*=1+(R.random()-.5)*.16; pts.append((x+np.cos(a)*L*.34+np.cos(a+q)*r_*L*.62,y+np.sin(a)*L*.34+np.sin(a+q)*r_*L*.62))
        sh=[(px+2.2*S,py+3.2*S) for px,py in pts]; d.polygon(sh,fill=(16,24,14,255)); d.polygon(pts,fill=(*[int(np.clip(q,0,255)) for q in c*dep],255)); half=pts[5:]+[(x,y)]; d.polygon(half,fill=(*[int(np.clip(q,0,255)) for q in c*dep*.84],255))
        for q in(0,.98,-.98): d.line([(x,y),(x+np.cos(a)*L*.30+np.cos(a+q)*L*.44,y+np.sin(a)*L*.30+np.sin(a+q)*L*.44)],fill=(*[int(np.clip(q2,0,255)) for q2 in c*dep*1.35+14],255),width=max(1,int(1.1*S)))
    cx,cy=768*S,968*S; LV=[]
    for j in range(17):
        a=-np.pi/2+(j/16-.5)*1.75+(R.random()-.5)*.25; x,y=cx+(j-8)*7*S,cy-abs(j-8)*2*S; L=(330+R.random()*150)*S*(1-.22*abs(j/8-1)); n=int(L/(9*S)); seg=[(x,y)]
        for i in range(n):
            u=i/n; a+=(R.random()-.5)*.34+(np.sign(np.cos(a)) if abs(np.cos(a))>.25 else 0)*.052*u*u*1.6; x+=np.cos(a)*9*S; y+=np.sin(a)*9*S; x=np.clip(x,530*S,1006*S); y=np.clip(y,528*S,1008*S); seg.append((x,y))
            for q in(1,-1):
                if R.random()<.80*(1-.35*u): LV.append((R.random()*.6+u*.4,x,y,a+q*(.7+R.random()*.9),(27-12*u+R.random()*9)*S,u))
        d.line(seg,fill=(74,58,42,255),width=int(2.4*S))
    LV.sort(key=lambda q:q[0])
    for i,(k0,x,y,a,L,u) in enumerate(LV):
        c=C([(50,80,40),(66,98,46),(44,70,38),(84,114,54)][R.integers(4)],.25); c=c*(1-u*.35)+np.array((120,146,66))*u*.35
        if R.random()<.035: c=C([(150,84,44),(138,56,40)][R.integers(2)],.2)
        lobed(x,y,a,L*.92,c,.52+.56*i/len(LV))
    im=im.resize((1024,1024),Image.LANCZOS); a=np.array(im).astype(float); al=a[...,3:]/255; rgb=a[...,:3]; fill=rgb.copy(); w=al.copy(); kb=K(1024)
    for r in(2,4,8,16,32):
        bb=np.stack([kb.blur(rgb[...,c]*al[...,0],r) for c in range(3)],-1); wa=kb.blur(al[...,0],r)[...,None]; q=bb/np.maximum(wa,1e-4); m=(w<.02)&(wa>.004); fill=np.where(m,q,fill); w=np.where(m,1,w)
    Image.fromarray(np.concatenate([np.clip(fill,0,255),a[...,3:]],-1).astype(np.uint8)).save(f'{out}/plants.png')
def nh(name,h,k_,b,ext='jpg'): # slopes in red and green, a mask in blue
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k_; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k_; l=np.sqrt(gx*gx+gy*gy+1); im=Image.fromarray((np.clip(np.stack([-gx/l*.5+.5,gy/l*.5+.5,b],-1),0,1)*255).astype(np.uint8)); im.save(f'{out}/{name}.{ext}',**({'quality':90} if ext=='jpg' else {}))
def cloth(): # a twill: threads over two, under two, each a little thicker or thinner than the last
    k=K(512); P=4.; X=k.X+k.n01(2.,4,60,seed=4)*1.6; Y=k.Y+k.n01(2.,4,60,seed=5)*1.6; u=X/P; v=Y/P; iu=np.floor(u).astype(int); iv=np.floor(v).astype(int); over=((iu+iv)%4<2); a=np.sin((u%1)*np.pi); b=np.sin((v%1)*np.pi); r=np.random.default_rng(5); ta=r.random(160)[iu%128]; tb=r.random(160)[iv%128]
    h=np.where(over,a*(.7+.5*ta)*(.75+.25*b),b*(.7+.5*tb)*(.75+.25*a)*.9); lint=k.n01(.8,60,seed=6); cam=np.clip(.35+.45*h+.35*(lint-.5)+.25*(k.n01(2.0,2,22,.8,1.25,seed=8)-.5),0,1); nh('cloth',h*.55+lint*.5+k.n01(2.,6,40,seed=7)*1.0,1.5,cam,'png')
def folds(): # how cloth hangs and bunches: soft ridges that split, join and fade
    k=K(512); w1=k.n01(2.6,1,14,seed=1)-.5; w2=k.n01(2.6,1,14,seed=2)-.5
    def ridge(n,seed,ax,ay,wp,p):
        q=k.spec(3.0,n,n*2.6,ax,ay,seed=seed)*.5; return np.exp(-np.abs(q+w1*wp)*p)
    a=ridge(3,11,.55,1.7,.8,3.2); b=ridge(6,12,.6,1.6,.9,3.0); c=ridge(12,13,.8,1.2,.6,2.6); m=k.n01(2.4,1,6,seed=14); h=a*1.0+b*.55*ss(.3,.7,m)+c*.22*ss(.7,.3,m); h=k.blur(h,2.2); hh=(h-h.min())/(h.max()-h.min()); nh('folds',hh*26,1.0,np.clip(hh*1.2-.05,0,1))
def hide(): # leather: a net of fine creases, pores, scuffs
    k=K(512); d,d2,i,z=k.worley(46,1.,3,.5); e=ss(.0,.28,d2-d); d,d3,i2,z2=k.worley(19,1.,9,.8); e2=ss(.0,.13,d3-d); sc=k.n01(1.7,3,60,seed=6); fine=k.n01(.7,60,seed=7); h=e*(.8+.6*i)*1.3+e2*1.5+sc*1.6+fine*.6; wear=np.clip(.25+.35*e+.25*e2+(sc-.5)*.9,0,1); nh('hide',k.blur(h,.7),1.25,wear)
def water():
    k=K(512); h=k.n01(2.0,3,60,1.0,.7,seed=1)*5+k.n01(1.5,12,120,seed=2)*1.6; gx=(np.roll(h,-1,1)-np.roll(h,1,1))*1.6; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*1.6; l=np.sqrt(gx*gx+gy*gy+1); Image.fromarray((np.stack([-gx/l*.5+.5,gy/l*.5+.5,ss(.55,.8,k.n01(1.6,4,90,seed=5))],-1)*255).astype(np.uint8)).save(f'{out}/water.jpg',quality=90)
def smoke(): # 4 billowing puffs with baked light from above (rg = light, a = density)
    A=np.zeros((512,512,4)); 
    for q in range(4):
        k=K(256); yy,xx=(k.Y-128)/128,(k.X-128)/128; D=np.zeros((256,256)); R=np.random.default_rng(40+q); H=np.zeros((256,256))
        for j in range(46):
            a=R.random()*6.28; r=R.random()**.6*.52; s=.16+R.random()*.22; x0,y0=np.cos(a)*r,np.sin(a)*r; d=1-np.hypot(xx-x0,yy-y0)/s; D=np.maximum(D,ss(0,.9,d)); H=np.maximum(H,np.sqrt(np.clip(d,0,1))*s*2)
        n=k.n01(1.8,2,90,seed=50+q); D=np.clip(D*1.15-(1-n)*.75,0,1)*ss(1.,.62,np.hypot(xx,yy)); H=k.blur(H+n*.35,2.2); gy=np.roll(H,-3,0)-np.roll(H,3,0); gx=np.roll(H,-3,1)-np.roll(H,3,1); L=np.clip(.62+gy*2.6-gx*.8+n*.18-.1,0,1); oy,ox=(q//2)*256,(q%2)*256; A[oy:oy+256,ox:ox+256,:3]=L[...,None]; A[oy:oy+256,ox:ox+256,3]=ss(0,.85,D)
    Image.fromarray((A*255).astype(np.uint8)).save(f'{out}/smoke.png')
def spray(): # 4 bursts of water: r = how thick, gb = which way the surface leans. The shader eats away the thin parts, so sheets tear into strings and drops
    A=np.zeros((512,512,3))
    for q in range(4):
        N=512; k=K(N); yy,xx=(k.Y-256)/256,(k.X-256)/256; R=np.random.default_rng(70+q); H=np.zeros((N,N)); n=k.n01(2.0,2,60,seed=80+q)
        def blob(x,y,s,v):
            c0,c1=int((x+1)*256),int((y+1)*256); w=int(s*256*3)+2; a,b,c,d=max(c1-w,0),min(c1+w,N),max(c0-w,0),min(c0+w,N)
            if a<b and c<d: H[a:b,c:d]+=v*np.exp(-((xx[a:b,c:d]-x)**2+(yy[a:b,c:d]-y)**2)/(s*s))
        fan=[6.28,2.3,6.28,1.5][q]; mid=[0,-1.57,0,-1.57][q]; ox,oy=[(0,0),(0,.62),(0,0),(0,.72)][q]; m=[34,30,0,20][q]
        for j in range(m): # strings of water thrown out from the middle, beading as they thin
            a=mid+(R.random()-.5)*fan; L=(.35+.55*R.random())*[.95,1.5,1,1.6][q]; w=.030+.030*R.random(); b=(R.random()-.5)*.5; ph=R.random()*6
            for t in np.linspace(0,1,54):
                an=a+b*t*t; r=.06+L*t; bead=.55+.45*np.sin(t*24+ph)*t; blob(ox+np.cos(an)*r,oy+np.sin(an)*r,w*(1-.62*t)*(.75+.4*bead),(.42-.18*t)*bead)
            blob(ox+np.cos(a+b)*(.06+L)*1.02,oy+np.sin(a+b)*(.06+L)*1.02,w*(.55+.4*R.random()),.75)
        if q==2: # a torn sheet
            r=np.hypot(xx,yy*1.15)+(k.n01(2.2,1,20,seed=93)-.5)*.7; d,d2,_,_=k.worley(9,1,5,.35); H+=ss(.74,.40,r)*(.30+.75*ss(.30,.02,d2-d)+.35*n)
        for j in range([46,40,40,60][q]):
            a=mid+(R.random()-.5)*fan*1.15; r=(.25+.7*R.random()**.7)*[1,1.5,.95,1.6][q]; blob(ox+np.cos(a)*r,oy+np.sin(a)*r,.010+.026*R.random()**2,.9)
        H=H*(.55+.9*n)*ss(1.,.86,np.maximum(np.abs(xx),np.abs(yy))); H=1-np.exp(-H*1.5); S=k.blur(H,1.6); gx=(np.roll(S,-2,1)-np.roll(S,2,1)); gy=(np.roll(S,-2,0)-np.roll(S,2,0))
        C=np.dstack([H,np.clip(.5-gx*1.5,0,1),np.clip(.5+gy*1.5,0,1)]); C=C.reshape(256,2,256,2,3).mean((1,3)); oy2,ox2=(q//2)*256,(q%2)*256; A[oy2:oy2+256,ox2:ox2+256]=C
    Image.fromarray((np.clip(A,0,1)*255).astype(np.uint8)).save(f'{out}/spray.jpg',quality=92,subsampling=0)
def decal(): # 4 marks: cracked stone, scorch, wet splash, root scar
    A=np.zeros((512,512,4)); k=K(256); yy,xx=(k.Y-128)/128,(k.X-128)/128; r=np.hypot(xx,yy); n=k.n01(1.7,3,90,seed=3); th=np.arctan2(yy,xx)
    d,d2,_,_=k.worley(6,1,7,.2); cr=ss(.07,.0,(d2-d)*(.5+r*1.4))*ss(1.,.35,r+(n-.5)*.4); A[0:256,0:256,:3]=col(22,20,22); A[0:256,0:256,3]=np.maximum(cr,ss(.34,.05,r+(n-.5)*.3)*.75)
    s=ss(1.,.15,r+(n-.5)*.5)*ss(1,.8,r); A[0:256,256:,:3]=col(18,14,12); A[0:256,256:,3]=s*.88
    s=ss(.62,.50,r+(n-.5)*.8); A[256:,0:256,:3]=col(28,34,38); A[256:,0:256,3]=s*.55
    # turned earth: soft clods round a dark middle (a scatter of single dark points looked like pepper on snow)
    rs=np.random.RandomState(7); ns=lambda c:np.array(Image.fromarray((rs.rand(c,c)*255).astype('uint8')).resize((256,256),Image.BICUBIC))/255.; m=ns(9)*.40+ns(22)*.34+ns(54)*.18+ns(120)*.08; al=ss(.0,.22,1.10-r*1.12-(1-m)*.95)*.86*ss(1.02,.72,r); al=np.maximum(al,ss(.60,.72,ns(40)*.5+m*.5)*ss(1.,.55,r)*ss(.2,.5,r)*.5); A[256:,256:,:3]=col(84,68,50)*np.clip(.72+.55*(ns(64)-.5)+.35*(m-.5),0,2)[...,None]; A[256:,256:,3]=np.clip(al,0,.92)
    Image.fromarray((np.clip(A,0,1)*255).astype(np.uint8)).save(f'{out}/decal.png')
ALL=[cliff,pebble,floor,moss,ashlar,pave,bark,caustic,noise,cloth,folds,hide,water,smoke,spray,plants,decal]
if __name__=='__main__':
    todo=[f for f in ALL if len(sys.argv)<2 or f.__name__ in sys.argv[1:]]
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex:
        for f in [ex.submit(q) for q in todo]: f.result()
