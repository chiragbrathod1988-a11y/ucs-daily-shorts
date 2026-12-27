# crop=(x,y,w,h) of chart; segs=[(start,end,[(t,caption)...])]; *gold*
R={}
R['1_car']=dict(head=['Trading seekhna','*car seekhne* jaisa hai'],crop=(230,150,620,430),segs=[
(255.43,257.95,[(255.43,'Humare liye market'),(256.6,'*10:15 baje* khulta hai')]),
(180.72,182.38,[(180.72,'Jab aapne *nayi car* seekhi thi')]),
(183.75,189.8,[(183.75,'tab aap car'),(185.9,'*bheed-bhaad* area mein chalate the'),(187.85,'ya morning-evening hours mein?')]),
(190.2,193.2,[(190.2,'Of course, koi ground mein'),(191.5,'jahan *khaali jagah* hai')]),
(200.35,206.3,[(200.35,'Khaali jagah par,'),(201.7,'environment ekdum *shaant* ho'),(203.9,'smooth road mile,'),(205.0,'koi *disturb* na kare')]),
(206.87,209.4,[(206.87,'Wahi cheez hum'),(207.9,'yahan *apply* karenge')]),
(242.98,258.0,[(242.98,'Ab hum yeh *strategy* seekh rahe hain'),(245.2,'hum *naye* hain'),(246.6,'to aisa environment chahiye'),(248.88,'jahan *volatility kam* ho'),(250.3,'aur market favour mein ho'),(252.05,'Yeh do cheez kab milegi?'),(253.4,'Jab *9:15 se 10:15* trade nahi karoge'),(255.43,'Humare liye market'),(256.6,'*10:15 baje* khulta hai')])])
R['2_whipsaw']=dict(head=['Main buy karta hoon,','market *gir jaata hai!*'],crop=(230,150,620,430),segs=[
(237.02,240.7,[(237.02,'Main *buy* karta hoon, neeche gir jaata hai'),(238.9,'phir *sell* karta hoon, upar chala jaata hai')]),
(209.97,229.9,[(209.97,'*9:15* se market khulta hai'),(211.6,'to bahut *fast* hota hai'),(213.6,'Ab usme kya hota hai?'),(215.6,'Humne yahan entry *buy* kar li'),(217.3,'yahan *stop loss* ho gaya'),(218.5,'humne *sell* kar diya'),(219.8,'Jab buy karna tha'),(221.2,'tab *kuch nahi* karte'),(222.2,'phir upar jaata hai, to *buy* karte hain'),(223.8,'wapas *stop loss*'),(225.0,'Yeh jo environment hai'),(226.6,'*9:15 se 10:15*')]),
(233.77,236.3,[(233.77,'sabse zyada *volatile* environment hai')]),
(240.76,242.9,[(240.76,'Yeh yahan par *isi liye* hota hai')])])
R['3_retail_trap']=dict(head=['*Gap down* khula?','Retailers yahin phaste hain'],crop=(360,100,750,520),segs=[
(395.25,398.75,[(395.25,'Yahan par jo hai, *yahin par*'),(397.0,'saare *retailers* maar khaate hain')]),
(371.95,377.05,[(371.95,'Hum kya *sochte* hain?'),(373.2,'*Gap down* khula hai market'),(374.9,'to aur *neeche* ja sakta hai')]),
(398.8,422.1,[(398.8,'Saare retailers yahin maar khaate hain'),(400.8,'*Kyun?* Kyunki woh dekhte hain'),(402.9,'ki *9:15* market khula'),(404.4,'main *sabse pehla* insaan banu'),(405.9,'market mein order *punch* karne wala'),(408.4,'Market *gap down* khula hai'),(409.9,'matlab yahan se *neeche* jayega'),(411.5,'neeche kahin *support* hoga'),(413.2,'main yahan *sell* karunga'),(415.3,'aur main *aaram se* baitha hoon'),(416.9,'*Hota kya hai?*'),(417.8,'Ek-do candle rehti hai'),(419.0,'aur yahan se market *BOOM!*'),(420.6,'Woh *kyun* hota hai? Reason samjho')])])
R['4_fake_seller']=dict(head=['Seller *asli* hai','ya *FAKE?*'],crop=(200,95,620,430),segs=[
(611.66,618.75,[(611.66,'Agar *low ke neeche* bhi'),(613.3,'seller close nahi karwa sakta'),(615.8,'matlab yeh *fake seller* hai')]),
(549.35,555.45,[(549.35,'Stock khula hai *gap down*'),(550.98,'Iska *low mark* karenge'),(552.3,'Agar iske andar *taakat* hai'),(553.4,'to is low ke neeche'),(554.4,'ek aur *red closing* dega')]),
(575.18,580.6,[(575.18,'Aapko *accuracy* chahiye'),(576.8,'*fake moves* nahi chahiye'),(579.0,'to *hourly chart* par aana padega')]),
(601.13,611.5,[(601.13,'Yeh *red candle* bani'),(602.8,'Red candle ke baad'),(604.0,'second scenario yeh hona chahiye'),(605.55,'ki low ke neeche *close na ho*'),(608.0,'Low ke neeche *close* ho gaya'),(609.3,'matlab seller mein *taakat* hai'),(610.5,'aur neeche le ja sakta hai')]),
(615.95,618.75,[(615.95,'Warna, yeh *fake seller* hai')])])
R['5_closing']=dict(head=['*Closing* ignore ki?','Phir trading mat karo'],crop=(210,100,760,527),segs=[
(652.88,659.35,[(652.88,'*Closing* is the most important thing'),(654.9,'in *price action*'),(656.1,'Agar aap closing ko *ignore* karte ho'),(658.0,'matlab trading ke *laayak nahi*')]),
(660.3,682.85,[(660.3,'*Wick* to banegi'),(661.4,'neeche tak jaake *wapas* aa gayi'),(663.0,'Matlab kya hua?'),(663.9,'sabke *stop loss* le liye'),(665.6,'aur *closing* yahan par di'),(667.7,'Iska matlab *closing important* hai'),(669.2,'koi paisa *rakh ke* ja raha hai'),(670.8,'Jo paisa rakh ke ja raha hai'),(672.0,'usko kuch to *confidence* hoga'),(673.3,'ki yahan se *upar* jayega'),(674.6,'Jo yahan paisa laga raha hai'),(676.0,'usne *bahut bada risk* liya hai'),(677.6,'kyunki *gap down* khula hai'),(679.2,'*red candle* bani hai'),(680.6,'aur woh iske saath *ladai* kar raha hai')])])
R['6_position']=dict(head=['Capacity 1 lakh,','position *10 lakh?*'],crop=(360,110,650,451),segs=[
(1606.55,1611.75,[(1606.55,'Aapki *position sizing*'),(1608.2,'Capacity *1 lakh* ki hai'),(1610.0,'aur buying kar dete ho *10 lakh* ki')]),
(1623.4,1628.0,[(1623.4,'Kyunki market *ek range* mein'),(1625.2,'seedha yahan tak nahi jayega'),(1626.5,'yeh *upar-neeche* hoga')]),
(1643.95,1653.5,[(1643.95,'Aapne *100 lot* le liye'),(1647.6,'to *dhadkan* kab badhegi?'),(1649.6,'Yahan tak to gaya'),(1650.7,'par uske pehle *neeche* yahan aaya')]),
(1655.8,1661.35,[(1655.8,'Yahan se neeche gaya hoga'),(1657.7,'phir *upar* aaya hoga'),(1659.2,'Yahan *dhadkan* phir se badh jayegi')]),
(1689.3,1696.75,[(1689.3,'*Kam position size* se start karo'),(1693.2,'Dheere dheere *confidence* aayega'),(1694.8,'to *1 se 2, 2 se 3, 3 se 4*')])])
R['7_gap']=dict(head=['*Gap down* kitna ho','tab gap maana jaye?'],crop=(360,110,650,451),segs=[
(1222.87,1238.6,[(1222.87,'Kitna gap ek *ideal gap* hai?'),(1224.8,'*0.5%, 1% ya 2%?*'),(1227.0,'Aisa koi *benchmark* nahi'),(1228.8,'Gap down matlab koi *seller* hai'),(1230.9,'Kabhi koi *bada* hota hai'),(1232.3,'*Minimum 1%* lekar chal sakte hain'),(1234.8,'*1%* le sakte hain'),(1236.0,'*Aadha percent* gap nahi,'),(1237.3,'woh *flat opening* hai')]),
(1251.25,1266.4,[(1251.25,'*Fair value gap* jo bolte hain'),(1252.8,'bahut saari *nayi terminology* aa rahi hai'),(1254.9,'ki yeh gap *cover* karne jayega'),(1257.2,'humein yeh sab mein *nahi padna*'),(1259.0,'Aaj tak *maine bhi*'),(1260.6,'itni achhi tarah nahi seekha'),(1262.6,'ki yeh sab *kya hai*'),(1264.6,'Yeh sab *jargons* hain')])])
R['8_timeframe']=dict(head=['*1 Hour* ya *15 Min?*','Naye trader kya chunein'],crop=(360,110,650,451),segs=[
(1301.2,1306.4,[(1301.2,'*Hourly* timeframe use karna better hai'),(1303.9,'ya *15 minute* par jaa sakte hain?')]),
(1306.55,1324.0,[(1306.55,'Jab *nayi strategy* start karo'),(1308.3,'tab *1 hour* se karo'),(1310.5,'Jaise jab aap *gaadi* seekhte ho'),(1312.1,'to *shaant environment* chahiye'),(1313.9,'*open road* chahiye'),(1315.2,'taaki accident na ho'),(1316.9,'Agar is strategy mein'),(1318.4,'aapko *comfort* aa jaata hai'),(1320.4,'lagta hai achha kaam kar rahi hai'),(1322.4,'to *15 minute* par aa sakte ho')]),
(1334.6,1347.4,[(1334.6,'Aapki *psychology* build up honi chahiye'),(1337.6,'ek *shaant environment* chahiye'),(1339.9,'jahan achhe se *trade* le sako'),(1342.2,'zyada *whipsaws* na aaye'),(1345.2,'woh aapko *hourly* par milega')])])
