import subprocess,numpy as np,json,os,sys
FPS=25;SR=48000
q=lambda t:round(t*FPS)
# (kind, start, end, bg/pop, chapter)
S=[
('talk',3416.68,3431.12,'p_h1','Preview'),
('talk',3462.44,3468.32,'p_h2',None),
('title',0,2.4,None,None),
('talk',120.88,124.32,None,None),
('talk',3322.60,3345.16,'p_a','Why so few people trade stock options'),
('talk',3345.36,3367.48,'p_b','What is trap trading?'),
('talk',3398.20,3409.28,None,None),
('talk',3413.36,3449.20,'p_b3',None),
('share',3488.00,3509.96,'upNone','Gap-up trap setup: the 15-minute rule'),
('share',3509.96,3527.32,'up0',None),
('share',3530.80,3562.00,'upNone',None),
('share',3562.00,3606.00,'up1','Follow-through check'),
('share',3606.00,3664.04,'up2','2nd candle + VWAP = trap confirmation'),
('share',3666.56,3704.60,'vwap','Why VWAP works for intraday'),
('share',3711.60,3724.92,'dn','Gap-down trap setup'),
('share',3765.16,3779.32,'rule',None),
('share',3851.20,3874.80,'emo','The emotion behind every gap'),
('share',3909.68,3917.60,'sl','Stop-loss and trailing'),
('share',3929.24,3931.84,'trail',None),
('share',3934.16,3942.36,'trail',None),
('share',3950.88,3957.32,'wrong',None),
('share',4018.64,4029.80,'gap','Gap and Run vs Gap and Fade'),
('share',4127.12,4139.20,'end',None),
('file','ins0.mp4',0,None,'AI Dashboard features'),
('talk',266.12,303.84,'p_r','Why capital protection comes first'),
('talk',594.92,604.36,'p_s','My first trade story'),
('talk',604.92,648.72,None,None),
('talk',650.56,712.60,'p_s2:9',None),
('talk',4335.04,4375.00,'p_k','Indicators vs price action & Hilega Milega'),
('file','ins1.mp4',0,None,'AI Dashboard & Telegram links'),
]
INS='/home/claude/ucs-daily-shorts/out/inserts/gaptrap/'
ENC=['-r','25','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-g','50','-video_track_timescale','12800','-an']
os.makedirs('seg',exist_ok=True)
def pcm(f,ss,n):
    r=subprocess.run(['ffmpeg','-v','error','-ss',f'{ss:.3f}','-i',f,'-t',f'{n/SR+0.05:.3f}','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout
    a=np.frombuffer(r,np.float32).reshape(-1,2).copy()
    return np.pad(a,((0,max(0,n-len(a))),(0,0)))[:n]
def nf(f): return int(subprocess.run(['ffprobe','-v','error','-select_streams','v','-count_packets','-show_entries','stream=nb_read_packets','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip().strip(','))
aud=[];t=0;ch=[];lst=[];prev=None
for i,(k,a,b,bg,c) in enumerate(S):
    out=f'seg/{i:02d}.mp4'
    if c: ch.append((t/FPS,c))
    if k=='file':
        f=INS+a;n=nf(f);cmd=['-i',f,'-map','0:v']
        au=pcm(f,0,n*SR//FPS)
    elif k=='title':
        n=q(b);cmd=['-loop','1','-r','25','-i','art/title.png','-vf',"scale=2112:1188,zoompan=z='1.1-0.1*min(on/10,1)':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d=1:s=1920x1080:fps=25,fade=t=in:d=0.12"]
        m=n*SR//FPS;x=np.arange(m)/SR
        h=np.sin(2*np.pi*(52*x+18*(1-np.exp(-x*18))))*np.exp(-x*3.2)*0.35+np.random.default_rng(1).normal(0,.05,m)*np.exp(-x*14)
        au=np.stack([h,h],1).astype(np.float32)
    else:
        n=q(b)-q(a);ss=q(a)/FPS
        inp=['-ss',f'{ss:.3f}','-i','src.mp4']
        if k=='talk':
            fc="[0:v]scale=1920:1080:flags=lanczos,unsharp=5:5:0.5,eq=gamma=1.06:saturation=1.05[v]"
            if bg:
                p,o=(bg.split(':')+['0.5'])[:2];o=float(o);d=5.5
                inp+=['-loop','1','-r','25','-t',f'{o+d+1}','-i',f'art/{p}.png']
                fc+=f";[1:v]format=rgba,fade=t=in:st={o}:d=0.3:alpha=1,fade=t=out:st={o+d}:d=0.3:alpha=1[p];[v][p]overlay=0:0:eof_action=pass[v]"
        else:
            inp+=['-loop','1','-r','25','-i',f'art/{bg}.png']
            fc=("[0:v]split=5[a][b][c][d][e];[a]crop=196:298:26:225,scale=360:547:flags=lanczos,eq=gamma=1.08[a1];"
                "[b]drawbox=x=446:y=226:w=116:h=36:color=white:t=fill,crop=610:242:446:226,scale=1200:476:flags=lanczos,unsharp=5:5:0.7[b1];"
                "[c]crop=162:110:1088:191,scale=260:177:flags=lanczos[c1];[d]crop=162:110:1088:315,scale=260:177:flags=lanczos[d1];[e]crop=162:110:1088:437,scale=260:177:flags=lanczos[e1];"
                "[1:v][a1]overlay=30:130[x];[x][b1]overlay=410:130[x];[x][c1]overlay=1630:130[x];[x][d1]overlay=1630:315[x];[x][e1]overlay=1630:500:shortest=1[v]")
        cmd=inp+['-filter_complex',fc,'-map','[v]']
        au=pcm('src.mp4',ss,n*SR//FPS)
        nxt=S[i+1] if i+1<len(S) else None
        fi=0 if (prev and prev[0]==k and abs(prev[2]-a)<.02) else 480
        fo=0 if (nxt and nxt[0]==k and abs(nxt[1]-b)<.02) else 720
        if fi: au[:fi]*=np.linspace(0,1,fi)[:,None]
        if fo: au[-fo:]*=np.linspace(1,0,fo)[:,None]
    if k=='talk' and bg or not os.path.exists(out):
        subprocess.run(['ffmpeg','-v','error','-y']+cmd+['-frames:v',str(n)]+ENC+[out],check=True)
        got=nf(out); 
        if got!=n: print('FRAMES',i,got,n)
    aud.append(au);lst.append(f"file '{i:02d}.mp4'");t+=n;prev=(k,a,b)
    print(i,k,n/25,flush=True)
open('seg/l.txt','w').write('\n'.join(lst))
x=np.concatenate(aud);x.tofile('seg/a.f32')
json.dump({'dur':t/FPS,'ch':ch},open('ch.json','w'))
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','seg/a.f32','-af','highpass=f=70,acompressor=threshold=-24dB:ratio=2.2:attack=12:release=180,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000','-c:a','aac','-b:a','192k','seg/a.m4a'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','seg/l.txt','-i','seg/a.m4a','-map','0:v','-map','1:a','-c','copy','-movflags','+faststart','final.mp4'],check=True)
print('done',t/FPS,ch)
