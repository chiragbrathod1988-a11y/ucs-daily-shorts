import cv2,numpy as np,subprocess,sys,re,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
from reels import R
W,H,F=1080,1920,30
FB='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
import os
FX=FB.replace('Bold','ExtraBold'); FX=FX if os.path.exists(FX) else FB
FM=FB.replace('-Bold','-Medium'); FM=FM if os.path.exists(FM) else FB
G=(245,197,66);WH=(255,255,255)
raw=subprocess.run('ffmpeg -v error -i src.mp4 -vn -ac 1 -ar 48000 -f f32le -',shell=True,capture_output=True).stdout
A=np.frombuffer(raw,np.float32);SR=48000
def snap(t):
    best=t;b=1e9
    for d in np.arange(-.12,.121,.02):
        i=int((t+d)*SR);e=float(np.sqrt((A[i-480:i+480]**2).mean()))+abs(d)*.02
        if e<b:b=e;best=t+d
    return round(best*F)/F
def rich(d,txt,f,cy,cx=W//2,maxw=1000):
    parts=[(p,i%2==1) for i,p in enumerate(txt.split('*')) if p]
    w=sum(d.textlength(p,font=f) for p,_ in parts);x=cx-w/2
    for p,g in parts:
        d.text((x,cy),p,font=f,fill=G if g else WH,anchor='lm',stroke_width=3,stroke_fill=(0,0,0));x+=d.textlength(p,font=f)
def fit(txt,path,size,maxw):
    t=txt.replace('*','')
    while ImageFont.truetype(path,size).getlength(t)>maxw:size-=2
    return ImageFont.truetype(path,size)
def cap_img(txt):
    im=Image.new('RGBA',(W,150),(0,0,0,0));d=ImageDraw.Draw(im);t=txt.replace('*','')
    f=ImageFont.truetype(FX,60)
    if f.getlength(t)<=1000:rich(d,txt,f,75)
    else:
        toks=re.findall(r'\*[^*]+\*|[^\s*]+',txt);ws=[]
        for k in toks:
            if k[0]=='*':ws+=['*%s*'%x for x in k.strip('*').split()]
            else:ws.append(k)
        n=min(range(1,len(ws)),key=lambda n:abs(len(' '.join(ws[:n]))-len(' '.join(ws[n:]))))
        L=[re.sub(r'\* \*',' ',' '.join(ws[:n])),re.sub(r'\* \*',' ',' '.join(ws[n:]))]
        fs=min(fit(l,FX,56,1000).size for l in L);f=ImageFont.truetype(FX,fs)
        rich(d,L[0],f,40);rich(d,L[1],f,108)
    return np.array(im)
def base(r):
    im=Image.new('RGB',(W,H),(8,8,8));d=ImageDraw.Draw(im)
    for y in range(H):
        v=int(8+16*max(0,1-abs(y-300)/500));d.line([(0,y),(W,y)],fill=(v+4,v+1,max(v-4,4)))
    d.text((W//2,150),'UPPERCIRCUIT STOCKS',font=ImageFont.truetype(FB,30),fill=G,anchor='mm')
    s=min(fit(l,FX,74,980).size for l in r['head']);f=ImageFont.truetype(FX,s)
    rich(d,r['head'][0],f,222);rich(d,r['head'][1],f,222+int(s*1.22))
    d.text((W//2,1288),'Sirf education ke liye  •  Investment advice nahi',font=ImageFont.truetype(FM,26),fill=(170,165,150),anchor='mm')
    return np.array(im)
def endcard():
    im=Image.fromarray(base({'head':['','']}));im=Image.new('RGB',(W,H),(8,8,8));d=ImageDraw.Draw(im)
    d.rounded_rectangle((60,330,1020,1500),40,outline=G,width=5)
    T=lambda y,t,s,c=WH,p=FX:rich(d,t,fit(t,p,s,880),y) if '*' in t else d.text((W//2,y),t,font=fit(t,p,s,880),fill=c,anchor='mm')
    T(430,'UPPERCIRCUIT STOCKS',58,G);T(505,'by Chirag Rathod',36,WH,FM)
    T(660,'Subah-shaam *ek naya lesson*',62)
    d.rounded_rectangle((190,740,890,860),60,fill=G);d.text((W//2,800),'FOLLOW + SUBSCRIBE',font=ImageFont.truetype(FX,50),fill=(10,10,10),anchor='mm')
    d.rounded_rectangle((120,940,960,1310),30,fill=(92,18,24));T(1000,'AI DASHBOARD',50,G)
    T(1080,'Stock Screeners  •  Heat Map',42,WH,FB);T(1145,'Nifty Overview  •  Stock Research',42,WH,FB)
    T(1240,'app.UpperCircuitStocks.com',46,G,FB)
    T(1410,'Sirf education ke liye  •  Investment advice nahi',30,(180,175,160),FM)
    return np.array(im)
def blend(fr,ov,y,k=1.0,dy=0):
    y+=dy;a=(ov[...,3:].astype(np.uint16)*int(k*255))//255
    roi=fr[y:y+ov.shape[0]];roi[:]=((roi.astype(np.uint16)*(255-a)+ov[...,:3].astype(np.uint16)*a)//255).astype(np.uint8)
def box(fr,img,x,y,w,h):
    fr[y:y+h,x:x+w]=cv2.resize(img,(w,h),interpolation=cv2.INTER_AREA if img.shape[1]>w else cv2.INTER_CUBIC);cv2.rectangle(fr,(x-2,y-2),(x+w+1,y+h+1),G,3)
CH=cv2.cvtColor(cv2.imread('ch.png'),cv2.COLOR_BGR2RGB)[330:795,376:1252]
def compose(src,b,r):
    fr=b.copy();p=src[12,12]
    if int(p[2])>150 and p[0]<70:
        q=src[760:1040:20,1572:1832:20].reshape(-1,3).astype(int)
        if ((q[:,2]>150)&(q[:,0]<90)).mean()>.9:
            box(fr,src[0:1026],20,440,1040,556);box(fr,CH,100,1320,880,467);return fr
        x,y,w,h=r['crop'];box(fr,src[y:y+h,x:x+w],20,380,1040,int(1040*h/w))
        box(fr,src[756:1048,1572:1832],545,1320,416,467);box(fr,src[756:1048,92:352],119,1320,416,467)
    else:
        x0=110 if r.get('A') else 1062
        box(fr,src[0:1020,x0:x0+771],20,380,1040,1375)
        z=fr[1110:1310,20:1060];z[:]=(z*0.3).astype(np.uint8)
        fr[1268:1310,150:930]=np.maximum(fr[1268:1310,150:930],b[1268:1310,150:930])
    return fr
KT=[190,200.4,201.5,202.5,203.5,206,207.5,209,211,211.6,212.2]
KX=[40,270,250,190,110,110,80,70,90,140,230]
def build(name,stills=False):
    r=R[name];b=base(r);segs=[];tot=0
    for s,e,c in r['segs']:
        s2,e2=snap(s),snap(e);segs.append((s2,e2,c));tot+=e2-s2
    END=3.0;ec=endcard();dur=tot+END
    if not stills:
        au=[]
        for s,e,_ in segs:
            x=A[int(s*SR):int(s*SR)+int(round((e-s)*SR))].copy();n=int(.012*SR);x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n);au.append(x)
        t=np.arange(int(END*SR))/SR
        ch=sum(.07*np.exp(-2.2*np.maximum(t-d,0))*(t>=d)*np.sin(2*np.pi*f*(t-d)) for d,f in[(.05,523.25),(.17,659.25),(.29,783.99)])
        sf.write('v.wav',np.concatenate(au),SR);sf.write('e.wav',ch.astype(np.float32),SR)
        subprocess.run('ffmpeg -v error -y -i v.wav -af highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=9,volume=2.8dB,alimiter=limit=0.84:level=false -ar 48000 v2.wav && ffmpeg -v error -y -i v2.wav -i e.wav -filter_complex "[0][1]concat=n=2:v=0:a=1" aud.wav',shell=True,check=True)
        out=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {F} -i - -i aud.wav -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest out/{name}.mp4',shell=True,stdin=subprocess.PIPE)
    k=0;st=[]
    for s,e,caps in segs:
        n=round((e-s)*F);cs=[(max(t,s),cap_img(x)) for t,x in caps]
        for c in range(len(cs)):
            pass
        idx=range(n) if not stills else sorted({min(n-1,int((max(t,s)-s+.4)*F)) for t,_ in caps})
        if not stills:
            pr=subprocess.Popen(f'ffmpeg -v error -ss {s-1e-3:.3f} -i src.mp4 -frames:v {n} -f rawvideo -pix_fmt rgb24 -',shell=True,stdout=subprocess.PIPE)
        for i in idx:
            if stills: buf=subprocess.run(f'ffmpeg -v error -ss {s+i/F:.3f} -i src.mp4 -frames:v 1 -f rawvideo -pix_fmt rgb24 -',shell=True,capture_output=True).stdout
            else: buf=pr.stdout.read(1920*1080*3)
            if len(buf)<1920*1080*3: buf=last
            last=buf
            t0=s+i/F
            fr=compose(np.frombuffer(buf,np.uint8).reshape(1080,1920,3),b,{**r,'A':name[0]=='5' and 1626<t0<1649})
            t=s+i/F;cur=[c for c in cs if c[0]<=t+.001]
            if cur:
                q=min(1,(t-cur[-1][0])/.12+.25);blend(fr,cur[-1][1],1118,q,int(14*(1-q)))
            fr[:8,:int(W*(k/(dur*F)))]=G;k+=1
            if stills: st.append(cv2.resize(fr,(270,480),interpolation=cv2.INTER_AREA))
            else: out.stdin.write(fr.tobytes())
    if stills:
        st.append(cv2.resize(ec,(270,480),interpolation=cv2.INTER_AREA))
        while len(st)%9:st.append(np.zeros((480,270,3),np.uint8))
        cv2.imwrite(f'st_{name}.jpg',cv2.cvtColor(np.vstack([np.hstack(st[i:i+9]) for i in range(0,len(st),9)]),cv2.COLOR_RGB2BGR))
    else:
        for i in range(int(END*F)):
            fr=ec if i>=5 else cv2.addWeighted(ec,(i+1)/6,fr,1-(i+1)/6,0);out.stdin.write(fr.tobytes())
        out.stdin.close();out.wait()
    print(name,round(dur,2),flush=True)
for n in (sys.argv[2:] or R): build(n,sys.argv[1]=='s')
