from PIL import Image,ImageDraw,ImageFont,ImageFilter
F='/usr/share/fonts/truetype/google-fonts/'
B=lambda s:ImageFont.truetype(F+'Poppins-Bold.ttf',s)
M=lambda s:ImageFont.truetype(F+'Poppins-Medium.ttf',s)
GOLD=(245,196,81);CREAM=(255,241,201);DARK=(10,8,5);RED=(240,77,77);GRN=(43,212,106)
logo=Image.open('/home/claude/ucs-daily-shorts/public/daily/logo.png').convert('RGB').crop((0,0,510,522))
def base():
    im=Image.new('RGB',(1920,1080),DARK)
    g=Image.new('RGB',(1920,1080),(0,0,0));d=ImageDraw.Draw(g);d.ellipse((400,-300,1500,700),fill=(60,42,8));g=g.filter(ImageFilter.GaussianBlur(220))
    from PIL import ImageChops
    return ImageChops.add(im,g)
def fit(d,t,f,s,w):
    while d.textlength(t,font=f(s))>w: s-=1
    return f(s)
CAM=(30,130,360,547);CH=(410,130,1200,476);R=[(1630,130+i*185,260,177) for i in range(3)]
def share(name,head,cards,active,note='Stock ka naam, price aur date hide kiye gaye hain  |  Sirf example'):
    im=base();d=ImageDraw.Draw(im)
    im.paste(logo.resize((94,100)),(30,12))
    d.text((145,28),head,font=B(46),fill=GOLD)
    s='Original: Trading Edge by PhonePe Invest';d.text((1890-d.textlength(s,font=M(26)),42),s,font=M(26),fill=CREAM)
    for x,y,w,h in [CAM,CH]+R: d.rounded_rectangle((x-4,y-4,x+w+3,y+h+3),6,outline=GOLD,width=4)
    d.rectangle((410,614,1609,676),fill=(26,20,8));w=d.textlength(note,font=M(26));d.text((1010-w/2,627),note,font=M(26),fill=CREAM)
    n=len(cards);gap=30;W=(1860-gap*(n-1))/n
    for i,(t,s) in enumerate(cards):
        x=30+i*(W+gap);on=(i==active or active==9);done=active is not None and i<active and active!=9
        fill=(245,196,81) if on else (28,21,9)
        d.rounded_rectangle((x,715,x+W,995),24,fill=fill,outline=GOLD,width=4 if on else 2)
        c=(12,9,4) if on else (CREAM if done else (150,138,108))
        d.text((x+30,735),t,font=fit(d,t,B,46,W-60),fill=c)
        for j,l in enumerate(s.split('\n')): d.text((x+30,815+j*52),l,font=fit(d,l,M,36,W-60),fill=c)
    s='For educational purposes only. Not investment advice or a buy/sell recommendation.';w=d.textlength(s,font=M(25));d.text((960-w/2,1022),s,font=M(25),fill=(200,188,155))
    im.save(f'art/{name}.png')
import os;os.makedirs('art',exist_ok=True)
U=[('1. WAIT','Pehle 15 min koi trade nahi\n1st candle ka high note karo'),('2. FOLLOW-THROUGH?','Koi candle 1st candle ke\nHIGH ke upar close hui?'),('3. TRAP CONFIRM','Nahi hui + 2nd candle\nVWAP ke NEECHE close')]
for a in (None,0,1,2): share(f'up{a}','GAP-UP TRAP SETUP',U,a)
D=[('1. GAP DOWN','1st 15-min candle red\nLow note karo'),('2. NO FOLLOW-THROUGH','1st candle ke LOW ke\nneeche close nahi'),('3. TRAP CONFIRM','2nd candle VWAP\nke UPAR close')]
share('dn','GAP-DOWN TRAP SETUP',D,9)
share('rule','THE TRAP RULE',[('2ND CANDLE = CONFIRMATION','1st candle ke baad wali candle VWAP ke upar ya neeche CLOSE ho,\ntabhi trap banta hai. 15 min ya 1 hour, rule same hai.')],9)
share('vwap','VWAP KYUN?',[('PRICE + VOLUME','Intraday mein volume\nbhi count hota hai'),('CROWD KA AVERAGE','Zyada log kahan\nparticipate kar rahe hain')],9)
share('emo','GAP = EMOTION',[('PANIC YA EUPHORIA','Gap ke peeche\ncrowd ka emotion hai'),('COMPOSURE','Decision shaant\ndimaag se lo'),('HAR DIN NAYA DIN','Kal ka result bhool ke\naaj ka trade dekho')],9)
share('sl','STOP-LOSS',[('GAP-UP TRAP KA STOP-LOSS','Entry candle se just pehle wali candle ke\nHIGH ke upar closing')],9)
share('trail','TRAILING',[('5 EMA LOW','Pehla trailing tool'),('ATR TRAILING STOP','Dusra trailing tool'),('DONO COMBINE','Dono ko saath mein use karo')],9)
share('wrong','WRONG SIDE OF THE TRADE',[('TRAP ROZ BANTA HAI','Hamare saamne banta hai, phir bhi hum\nhamesha wrong side par hote hain')],9)
share('gap','GAP TRADE KE 2 TAREEKE',[('GAP & RUN','Gap hua aur price\nusi direction mein gaya'),('GAP & FADE','Gap hua, par price\nwapas palat gaya')],9)
share('end','YAHI PROBLEM HAI',[('MAIN KHAREEDTA HOON, GIR JATA HAI','Main bechta hoon, upar chala jata hai.\nTrap samjho, tab ye pattern dikhega.')],9)
# title
im=base();d=ImageDraw.Draw(im);im.paste(logo.resize((302,320)),(809,60))
for t,y,s,c in [('GAP UP. GAP DOWN.',420,90,CREAM),('TRAP!',530,240,GOLD),('15-Minute Candle + VWAP Setup  |  Chirag Rathod',870,48,CREAM)]:
    w=d.textlength(t,font=B(s));d.text((960-w/2,y),t,font=B(s),fill=c)
im.save('art/title.png')
def pop(name,l1,l2,c=GOLD):
    im=Image.new('RGBA',(1920,1080),(0,0,0,0));d=ImageDraw.Draw(im)
    w=max(d.textlength(l1,font=B(58)),d.textlength(l2,font=M(36)))+80
    d.rounded_rectangle((60,790,60+w,965),22,fill=(10,8,5,235),outline=c,width=4)
    d.text((100,805),l1,font=B(58),fill=c);d.text((100,890),l2,font=M(36),fill=CREAM);im.save(f'art/{name}.png')
pop('p_h1','GAP UP = CE?  GAP DOWN = PE?','Yahin zyada traders trap hote hain',RED)
pop('p_h2','HAR TRAP KA EK TRAP HOTA HAI','Aaj wahi seekhenge')
pop('p_a','STOCK OPTIONS','Bahut kam log isme conviction bana paate hain')
pop('p_b','INTRADAY = TRAP TRADING','Monthly, weekly, daily chart padhne se shuruaat')
pop('p_b3','GAP KE BAAD TRAP KAISE BANTA HAI?','Jo trap hue hain, unke against sochna hai')
pop('p_r','CAPITAL PROTECTION FIRST','Rules overnight badal sakte hain')
pop('p_s','MERA PEHLA TRADE','Dost ke account se, papa ko bina bataye')
pop('p_s2','JIS DIN LIYA, USI DIN TOP BANA','Aankh band karke trade karne ka lesson',RED)
pop('p_k','INDICATOR YA PRICE ACTION?','Aur Hilega Milega naam ki kahani')
