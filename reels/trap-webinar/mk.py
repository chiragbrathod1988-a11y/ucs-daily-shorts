import cv2,numpy as np,subprocess,sys,re,json,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
W,H,F,SR=1080,1920,25,48000
P='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf';PM=P.replace('Bold','Medium')
G=(245,197,66);WH=(255,255,255)
Y0,PH=300,1152
raw=subprocess.run('ffmpeg -v error -i src.mp4 -vn -ac 1 -ar 48000 -f f32le -',shell=True,capture_output=True).stdout
A=np.frombuffer(raw,np.float32)
# (kind, start, end, captions)
S=[('face',15.62,17.94,[(15.62,'Market ne *exactly wahi* kiya'),(16.85,'jo maine *kal sikhaya* tha')]),
('face',3.58,8.98,[(3.58,'Aaj hai *30 December*'),(5.3,'aur kal, jaise maine'),(6.3,'mere kal ke *webinar* mein'),(7.6,'sikhaya tha: *Trap Trading*')]),
('face',17.94,23.30,[(17.94,'*First one hour* ki candle'),(19.1,'bahut achhi *green* thi'),(20.25,'uske baad takriban'),(22.1,'*300 point* ka fall')]),
('face',29.72,36.66,[(29.72,'To woh *kaise hua?*'),(30.5,'Main aapko *screen par* bata dunga'),(32.1,'aur hamare *dashboard* ne'),(33.9,'kis tarah *capture* kiya'),(35.0,'woh bhi batata hoon')]),
('dash',46.58,54.55,[(46.58,'Yeh hamara *dashboard* hai'),(47.9,'iske andar *Intraday Trap* hai'),(49.8,'Trap ka humne *scanner* banaya hai'),(51.8,'aaj ke jitne bhi *stock options*')]),
('sixty',54.72,62.34,[(54.72,'*60 scan* aaye the'),(55.8,'matlab *60 stocks* the'),(57.1,'jinmein *trapping* hui thi'),(58.5,'*first one hour* ke andar'),(59.9,'*Hourly* sabse best hota hai')]),
('chart',165.95,172.42,[(165.95,'Aaj ka *Nifty hourly* dekho'),(168.55,'*Proper trap* hua hai'),(170.1,'jo maine *kal sikhaya* tha'),(171.3,'exactly aaj *wahi hua*')]),
('chart',173.66,177.78,[(173.66,'First one hour *green*'),(174.6,'uske baad *red*'),(175.2,'*VWAP* ke neeche close'),(176.95,'aur yeh *fall* hai')]),
('trap',131.86,140.82,[(131.86,'Is tarah ki *learnings*'),(133.0,'main *free* mein sikha raha hoon'),(134.95,'Kal ka *free webinar*'),(136.8,'jisne bhi *attend* kiya hoga'),(138.75,'usko pata hoga'),(139.5,'aaj *trap* kaise bana')]),
('face',243.62,246.98,[(243.62,'Agar *free* mein learning chahte ho'),(244.95,'to mera webinar aaj *8 baje* hai')]),
('face',247.04,250.95,[(247.04,'Zaroor *join* karna'),(248.05,'*miss mat* karna'),(248.75,'*Link* neeche description mein hai')])]
def rms(t,n=.03):
    i=int(t*SR);return float(np.sqrt((A[i:i+int(n*SR)]**2).mean()))
def tight(a,b):  # remove silences > .22s inside, keep .10
    ts=np.arange(a,b,.02);q=np.array([rms(t) for t in ts])<.011
    out=[];s=a;i=0
    while i<len(ts):
        if q[i]:
            j=i
            while j<len(ts) and q[j]:j+=1
            t0,t1=ts[i],(ts[j] if j<len(ts) else b)
            if t1-t0>.22:
                if t0>s+.05:out.append([s,t0+.05])
                s=t1-.05
            i=j
        else:i+=1
    if b-s>.08:out.append([s,b])
    return [[round(x*F)/F,round(y*F)/F] for x,y in out]
def font(t,s,maxw,p=P):
    t=t.replace('*','')
    while ImageFont.truetype(p,s).getlength(t)>maxw:s-=2
    return ImageFont.truetype(p,s)
def rich(d,txt,f,cy,sw=0,cx=W//2):
    ps=[(p,i%2) for i,p in enumerate(txt.split('*')) if p];x=cx-sum(f.getlength(p) for p,_ in ps)/2
    for p,g in ps:
        d.text((x,cy),p,font=f,fill=G if g else WH,anchor='lm',stroke_width=sw,stroke_fill=(0,0,0));x+=f.getlength(p)
def cap(txt):
    im=Image.new('RGBA',(W,130),(0,0,0,0));d=ImageDraw.Draw(im);f=font(txt,62,930);w=f.getlength(txt.replace('*',''))
    d.rounded_rectangle((W/2-w/2-28,14,W/2+w/2+28,116),24,fill=(0,0,0,205));rich(d,txt,f,65);return np.array(im)
def base():
    im=Image.new('RGB',(W,H),(9,9,9));d=ImageDraw.Draw(im)
    d.text((W//2,92),'UPPERCIRCUIT STOCKS',font=ImageFont.truetype(P,28),fill=G,anchor='mm')
    f=font('Aaj market ne wahi kiya!',72,1000)
    rich(d,'*TRAP TRADING:* kal sikhaya,',font('TRAP TRADING: kal sikhaya,',66,1000),160)
    rich(d,'aaj market ne *wahi kiya!*',font('aaj market ne wahi kiya!',66,1000),240)
    d.rounded_rectangle((60,1476,1020,1562),43,fill=G)
    d.text((W//2,1519),'FREE WEBINAR  •  AAJ RAAT 8 BAJE',font=font('FREE WEBINAR  •  AAJ RAAT 8 BAJE',42,880),fill=(12,12,12),anchor='mm')
    d.text((W//2,1598),'Sirf education ke liye  •  Investment advice nahi',font=ImageFont.truetype(PM,28),fill=(185,180,165),anchor='mm')
    return np.array(im)
lut=np.array([min(255,255*((i/255)**.76)*1.02) for i in range(256)],np.uint8)
def bright(x):
    x=lut[x];h=cv2.cvtColor(x,cv2.COLOR_RGB2HSV).astype(np.float32);h[...,1]*=1.14
    x=cv2.cvtColor(np.clip(h,0,255).astype(np.uint8),cv2.COLOR_HSV2RGB).astype(np.float32);x*=(1.02,1,.985);return np.clip(x,0,255).astype(np.uint8)
def crop(src,cx,cy,w,ow,oh):
    h=w*oh/ow;M=np.float32([[ow/w,0,-(cx-w/2)*ow/w],[0,oh/h,-(cy-h/2)*oh/h]])
    return cv2.warpAffine(src,M,(ow,oh),flags=cv2.INTER_AREA if w>ow else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
dash=cv2.cvtColor(cv2.imread('dash.png'),cv2.COLOR_BGR2RGB)
def ease(x):x=min(1,max(0,x));return 1-(1-x)**3
def top(kind,src,p,tl):
    o=np.zeros((560,W,3),np.uint8);o[:]=(14,13,11)
    if kind=='chart':
        return crop(src,1320,650,1360-60*ease(p),W,560)
    im=Image.fromarray(o);d=ImageDraw.Draw(im)
    if kind in('dash','sixty'):
        st=dash[545:760,150:1230];im.paste(Image.fromarray(st),(0,20))
        if kind=='dash':
            d.text((W//2,330),'INTRADAY TRAP SCANNER',font=font('INTRADAY TRAP SCANNER',70,960),fill=G,anchor='mm')
            d.text((W//2,425),'1 hour timeframe  •  Stock options',font=ImageFont.truetype(PM,42),fill=WH,anchor='mm')
        else:
            d.text((W//2,350),str(int(60*ease(tl/.9))),font=ImageFont.truetype(P,210),fill=G,anchor='mm')
            d.text((W//2,492),'stocks mein trapping  •  first one hour',font=ImageFont.truetype(PM,42),fill=WH,anchor='mm')
    else:
        # illustration: opening green candle, close below VWAP, fall
        C=[(330,150,120,350,1),(170,240,150,265,0),(240,335,225,350,0),(330,400,315,420,0),(395,455,380,475,0)]
        n=tl/.75
        vw=[(90,300),(300,262),(480,256),(660,275),(840,300),(1000,325)]
        for i,(a,b,hi,lo,g) in enumerate(C):
            q=ease(n-i)
            if q<=0:continue
            x=190+i*175;c=(46,170,120) if g else (225,70,70);yb=a+(b-a)*q
            d.line((x,min(hi,a),x,min(lo,max(a,yb)+20)),fill=c,width=6);d.rounded_rectangle((x-48,min(a,yb),x+48,max(a,yb)+1),6,fill=c)
        d.line(vw,fill=(90,150,255),width=6,joint='curve');d.text((985,285),'VWAP',font=ImageFont.truetype(P,32),fill=(120,170,255),anchor='mm')
        d.text((40,36),'TRAP KAISE BANTA HAI',font=ImageFont.truetype(P,40),fill=G,anchor='lm');d.text((1040,36),'Illustration',font=ImageFont.truetype(PM,28),fill=(170,165,150),anchor='rm')
        if n>1:d.text((190,395),'1st hour green',font=ImageFont.truetype(PM,32),fill=WH,anchor='mm')
        if n>3:d.text((560,505),'VWAP ke neeche close, phir fall',font=ImageFont.truetype(PM,36),fill=WH,anchor='mm')
    return np.array(im)
grad=(np.linspace(1,.25,230)**1.0)[:,None,None].astype(np.float32)
def frame(kind,src,b,p,tl,z,t):
    fr=b.copy()
    if kind=='face':
        cx=1455 if t<40 else 1510
        fr[Y0:Y0+PH]=bright(crop(src,cx,872 if t<40 else 880,(1450/z)*(1-.03*p),W,PH))
    else:
        fr[Y0:Y0+560]=top(kind,src,p,tl);cam=src[283:505,2403:2810]
        cam=cv2.resize(cam,(W,589),interpolation=cv2.INTER_LANCZOS4);cam=cv2.addWeighted(cam,1.35,cv2.GaussianBlur(cam,(0,0),4),-.35,0)
        fr[Y0+566:Y0+PH]=bright(cam[:PH-566]);fr[Y0+560:Y0+566]=G
    r=fr[Y0+PH-230:Y0+PH];r[:]=(r*grad).astype(np.uint8)
    fr[Y0-4:Y0]=G;fr[Y0+PH:Y0+PH+4]=G
    return fr
def endcard():
    im=Image.new('RGB',(W,H),(9,9,9));d=ImageDraw.Draw(im);d.rounded_rectangle((60,380,1020,1440),40,outline=G,width=5)
    T=lambda y,t,s,c,p=P:d.text((W//2,y),t,font=font(t,s,860,p),fill=c,anchor='mm')
    T(480,'UPPERCIRCUIT STOCKS',54,G);T(550,'by Chirag Rathod',36,WH,PM)
    T(720,'FREE WEBINAR',104,G);T(840,'Trap Trading seekho',60,WH)
    d.rounded_rectangle((150,930,930,1060),64,fill=G);T(995,'AAJ RAAT 8 BAJE',66,(12,12,12))
    T(1160,'Link description mein',54,WH);T(1235,'FOLLOW + SUBSCRIBE',44,G)
    T(1370,'Sirf education ke liye  •  Investment advice nahi',30,(185,180,165),PM);return np.array(im)
def over(fr,ov,y,k):
    a=ov[...,3:].astype(np.float32)/255*k;r=fr[y:y+ov.shape[0]];r[:]=(r*(1-a)+ov[...,:3]*a).astype(np.uint8)
stills=sys.argv[1]=='s'
b=base();cl=[]
for i,(k,s,e,c) in enumerate(S):
    c=[(t,cap(x)) for t,x in c]
    for j,(x,y) in enumerate(tight(s,e)):cl.append((k,x,y,c,i,s))
tot=sum(y-x for _,x,y,*_ in cl);END=2.6;dur=tot+END;print('cuts',len(cl),'dur',round(dur,2),[(k,round(x,2),round(y,2)) for k,x,y,*_ in cl])
if stills:
    cap0=cv2.VideoCapture('src.mp4');o=[]
    for k,s,e,c in S:
        t=(c[-1][0]+.4);cap0.set(0,t*1000);f=cv2.cvtColor(cap0.read()[1],cv2.COLOR_BGR2RGB);fr=frame(k,f,b,.5,4,1,t);over(fr,cap(c[-1][1]),1322,1);o.append(cv2.resize(fr,(360,640),interpolation=cv2.INTER_AREA))
    o.append(cv2.resize(endcard(),(360,640)));cv2.imwrite('st.jpg',cv2.cvtColor(np.vstack([np.hstack(o[:6]),np.hstack(o[6:12])]),cv2.COLOR_RGB2BGR));sys.exit()
au=[];wh=[];pos=0;lk=None
for k,x,y,_,i,_s in cl:
    q=A[int(x*SR):int(x*SR)+round((y-x)*SR)].copy();n=int(.01*SR);q[:n]*=np.linspace(0,1,n);q[-n:]*=np.linspace(1,0,n);au.append(q)
    if lk and k!=lk:wh.append(pos)
    lk=k;pos+=y-x
sf.write('v.wav',np.concatenate(au),SR)
wh.append(pos);fx=np.zeros(int(dur*SR)+SR,np.float32);rng=np.random.default_rng(1);n=int(.35*SR)
w=np.convolve(rng.standard_normal(n),np.ones(24)/24,'same')*np.sin(np.linspace(0,np.pi,n))**2*.16
for p in wh:
    a=max(0,int((p-.17)*SR));fx[a:a+n]+=w
t=np.arange(int(2.2*SR))/SR;a=int(pos*SR)
fx[a:a+len(t)]+=sum(.06*np.exp(-2.4*np.maximum(t-d,0))*(t>=d)*np.sin(2*np.pi*f*(t-d)) for d,f in[(.05,523.25),(.17,659.25),(.29,783.99)])
sf.write('fx.wav',fx[:int(dur*SR)],SR)
subprocess.run(f'ffmpeg -v error -y -i v.wav -af "highpass=f=75,afftdn=nr=8:nf=-45,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-14:TP=-1.5:LRA=8,apad=whole_dur={dur}" -ar 48000 v2.wav && ffmpeg -v error -y -i v2.wav -i fx.wav -filter_complex "[0][1]amix=2:normalize=0,alimiter=limit=0.85:level=false" -t {dur} aud.wav',shell=True,check=True)
out=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {F} -i - -i aud.wav -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -movflags +faststart -shortest out.mp4',shell=True,stdin=subprocess.PIPE)
fno=0;prev=None;pk=None
for ci,(k,x,y,c,i,s) in enumerate(cl):
    n=round((y-x)*F);z=1.0 if ci%2==0 else 1.09
    pr=subprocess.Popen(f'ffmpeg -v error -ss {max(0,x-.001):.3f} -i src.mp4 -frames:v {n} -f rawvideo -pix_fmt rgb24 -',shell=True,stdout=subprocess.PIPE)
    fade=k!=pk
    for j in range(n):
        bf=pr.stdout.read(2880*1704*3)
        if len(bf)==2880*1704*3:src=np.frombuffer(bf,np.uint8).reshape(1704,2880,3)
        t=x+j/F;fr=frame(k,src,b,j/n if k=='face' else (t-s)/8,t-s,z,t)
        if fade and prev is not None and j<5:fr=cv2.addWeighted(fr,(j+1)/6,prev,1-(j+1)/6,0)
        cur=[q for q in c if q[0]<=t+.02]
        lay=fr.copy() if j==n-1 else None
        if cur:over(fr,cur[-1][1],1322,min(1,.5+(t-cur[-1][0])/.16))
        fr[:8,:int(W*fno/(dur*F))]=G;fno+=1;out.stdin.write(fr.tobytes())
    prev=lay;pk=k;pr.wait()
ec=endcard()
for j in range(round(END*F)):
    fr=ec if j>=6 else cv2.addWeighted(ec,(j+1)/7,prev,1-(j+1)/7,0);out.stdin.write(fr.tobytes())
out.stdin.close();out.wait()
