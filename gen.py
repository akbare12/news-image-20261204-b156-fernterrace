from PIL import Image, ImageDraw, ImageFont
import math, os

W, H = 1680, 2240
INK = (23, 33, 27); CREAM = (247, 243, 230); PAPER = (252, 250, 241)
FERN = (18, 59, 42); FERN2 = (46, 125, 91); SAGE = (220, 232, 216)
AMBER = (233, 161, 59); RUST = (199, 81, 47); TEAL = (24, 105, 110)
SLATE = (62, 78, 92); GOLD = (176, 124, 32); PLUM = (105, 62, 96)
FD = "/usr/share/fonts/truetype/dejavu/"
def F(s, b=False, serif=False):
    n = ("DejaVuSerif-Bold.ttf" if b else "DejaVuSerif.ttf") if serif else ("DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf")
    return ImageFont.truetype(FD + n, s)
def wrap(d, t, f, w):
    out, cur = [], ""
    for word in t.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=f) <= w or not cur:
            cur = trial
        else:
            out.append(cur); cur = word
    if cur: out.append(cur)
    return out
def block(d, x, y, t, f, w, fill=INK, lh=None, maxlines=99):
    lh = lh or int(f.size * 1.18)
    for line in wrap(d, t, f, w)[:maxlines]:
        d.text((x, y), line, font=f, fill=fill); y += lh
    return y
def rr(d, box, r, fill, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)
def chip(d, x, y, t, fill, fg=(255, 255, 255), s=14):
    f = F(s, True); w = d.textlength(t, font=f) + 16
    rr(d, (x, y, x + w, y + s + 10), 6, fill)
    d.text((x + 8, y + 4), t, font=f, fill=fg)
    return x + w

LEADS = [
 (1,"INDONESIA · PAPUA","62 dead in Papua, 2 in Kendari","Police said Friday the unrest toll was 62 + 2 = 64 dead, 69 injured, 11,111 displaced; Wamena alone 39 dead. Main unrest was 1-2 Dec.","Reuters · AP","OFFICIAL","papua",RUST,"64"),
 (2,"RUSSIA · NUCLEAR SITE","5 workers dead at Sarov","Thursday-night blast, disclosed Friday: a powder charge exploded by itself at a conventional, non-nuclear ammo facility. Fire out, radiation normal, no public threat.","Reuters · AP","OFFICIAL · THU NIGHT","sarov",RUST,"5"),
 (3,"UKRAINE · WAR","Ukraine hits explosives plant","Kyiv said it struck the Sverdlov explosives plant at Dzerzhinsk, Nizhny Novgorod, overnight into Friday; the 53rd GRAU Arsenal was also a target. Governor: 2 industrial sites damaged by drones.","Reuters · Ukraine General Staff","REPORTED","drone",SLATE,"2"),
 (4,"GAZA · AID","Displacement sites 'disaster zones'","Gaza's Winter Emergency Committee said Friday camps are disaster zones and urged moving to higher ground. 22,500 flooded/damaged tents was Thursday's figure; a drowned 5-year-old died Wednesday.","Anadolu · ANTARA","REPORTED","tents",TEAL,"!"),
 (5,"IRAN · HORMUZ","CLAIM: 3 tankers hit mines","IRGC claimed Friday 3 tankers hit mines overnight and burned: 2 north of Khasab, 1 near Musandam. No names/casualties, unverified; distinct from 1 and 3 Dec claims.","AP · Arab News","CLAIM - UNVERIFIED","tanker",RUST,"3?"),
 (6,"RUSSIA · UK / FRANCE","Transcript row escalates","Friday: UK envoy Nigel Casey called the Burnham-Macron transcript fake at Russia's MFA; France summoned a senior Russian official. Alleged call: 16 Oct.","Reuters · AP","CONFIRMED","flags",PLUM,"16 Oct"),
 (7,"UNITED STATES · JOBS","Payrolls fall 6,000 in November","Released Friday: payrolls -6,000 vs forecast +90,000. Jobless rate 4.1% to 4.0% as labour force shrank. October revised +144,000.","Reuters · BLS","OFFICIAL","jobs",SLATE,"-6k"),
 (8,"INDIA · RATES","RBI hikes repo rate to 6.00%","Friday: +50 bp from 5.50%, MPC vote 5-1. October retail inflation 6.09%, above the 6% tolerance ceiling; stance stays 'calibrated tightening'.","RBI · Reuters","OFFICIAL","bank",GOLD,"6.00%"),
 (9,"MARKETS · CRYPTO","Bitcoin tests $50,000","Friday snapshot, not a close: BTC tested $50,000, around $51,100, lowest since Aug 2024 (CoinDesk). US spot Bitcoin ETFs lost $715.6m on Thursday.","CoinDesk · Reuters","TODAY SNAPSHOT","btc",AMBER,"$51.1k"),
 (10,"TECH · OPENAI","OpenAI revenue flat near $50bn","WSJ reported Friday annualised revenue to end-November was about $50bn, flat for about two months and almost 20% below the Q4 internal target. Nvidia fell about 4% early.","WSJ · Investopedia","REPORTED","chip",TEAL,"$50bn"),
 (11,"SOUTH KOREA · COURTS","Yoon sentence cut 30 to 23 years","Seoul appeals court Friday cut Yoon Suk Yeol's term in the drone-to-North-Korea case, tied to a 2024 martial-law pretext. Kim Yong-hyun also 23 years; Yeo In-hyung 10.","Reuters · Yonhap","CONFIRMED","court",PLUM,"23y"),
 (12,"NORTH KOREA · SUBMARINE","Nuclear sub 'final stage'","South Korean military intelligence, disclosed Friday: exterior of the first nuclear-powered submarine, said to be 8,700 tons, is in final construction. Reactor fit and service date unclear.","Reuters · Yonhap","REPORTED","sub",SLATE,"8,700t"),
 (13,"SAUDI ARABIA · HOUTHI","Missile intercepted, 2nd night","Saudi air defence intercepted a Houthi cruise missile toward the Riyadh region Friday, a second straight night. Debris that injured four people was Thursday, not Friday.","Al Jazeera · Gulf News/SPA","REPORTED","missile",RUST,"2nd"),
]

ALSO = [
 (14,"OECD","raises global growth to 3.2% in 2026, 3.3% in 2027-28, published Friday","OECD · Reuters"),
 (15,"EU DUTIES","anti-subsidy duties on Chinese tyres 23.89-24.01%, light thermal paper 28.8-70.5%, five years","Reuters · MLex"),
 (16,"MERCOSUR","leaders meet in Montevideo amid Milei-Lula tension, joint vs solo trade deals debated","Reuters · CNA"),
 (17,"HONG KONG","Abby Choi's ex-husband and two ex-in-laws guilty Friday, jailed for life","AP · BBC"),
 (18,"ETHIOPIA","parliament Friday brings amended constitution into force 8 Dec; amendments passed Thu 3 Dec","Abay Times/Fana · EBC"),
 (19,"SHADOW FLEET","France and UK lead Paris talks Friday, about 40 countries, sanctions on fuel ships to Russia","Reuters · Le Monde"),
 (20,"ESTONIA","FM Tsahkna warns Friday Estonia would close the Baltic to Russia if it attacks EU/NATO","RND/Spiegel · DW"),
 (21,"KYIV","mayor declares Friday a day of mourning; city at times has 700 MW of 1,600 MW needed","Reuters · SRN News"),
 (22,"SYRIA","bodies of 4 officers reach Damascus Friday; died Thursday in Saudi, officially training accident","SANA · Middle East Eye"),
 (23,"TRUMP","says Friday he does not expect Putin at Florida G20 summit 14-15 Dec; Russia sends senior official","AP · NY Post"),
 (24,"BOLTON","faces sentencing Friday 09:30 EST; prosecutors seek 5 years and $2.25m fine, outcome unconfirmed","Reuters · AP"),
 (25,"JAPAN","weighs five-year defence budget about 70 trillion yen ($439bn) vs current 43 trillion; not final","Reuters · Traders Union"),
 (26,"FRANCE / TESLA","backs EU authorisation of Tesla assisted driving Friday, ahead of 15 Dec vote","Reuters · CryptoBriefing"),
 (27,"EU BANKS","six public banks plan defence-infrastructure fund of at least 500m euros, two funds from 2027","Reuters · Euronext"),
 (28,"TESLA CHINA","starts assisted-driving upgrade to some models Friday; activation 2-6 weeks after delivery","Reuters · CarNewsChina"),
 (29,"KIOXIA","files draft US listing registration Friday; buyback up to 25% of shares, 2.2 trillion yen","Reuters · Morningstar"),
 (30,"AIRASIA","announces Friday mandatory carbon surcharge RM2-RM15 on international flights from 15 Jan","Reuters · AFP"),
 (31,"INDIA MARKETS","Sensex closes Friday +429.57 (0.52%) at 83,796.94; Nifty +50.40 at 25,698.90","Hindu BusinessLine · TradeBrains"),
 (32,"EUROPE MARKETS","shares open lower Friday, STOXX 600 -0.25% at 654.91, 08:00 GMT, after six rising sessions","Reuters · Sharecast"),
 (33,"OIL / GOLD","Brent about $93, gold about $3,735/oz in Friday snapshot amid US-Iran tension","Moneycontrol · Hindu BusinessLine"),
 (34,"F1 ABU DHABI","Verstappen fastest in Friday FP1, 1:26.381; Leclerc +0.254, Hamilton +0.292","BBC · F1i"),
 (35,"REAL MADRID","announces Friday captain Fede Valverde extends contract to 30 June 2031","Real Madrid · Reuters"),
 (36,"CRICKET","Andhra chase 204/5 to beat Punjab 203/8 by five wickets, first Syed Mushtaq Ali final","IANS · UniqueScores"),
 (37,"BCCI","KL Rahul replaces Shreyas Iyer as India ODI vice-captain vs Sri Lanka 13-27 Dec","Reuters · ESPNcricinfo"),
 (38,"INDIA POLITICS","Captain Amarinder Singh leaves BJP, returns to Congress Friday after five years","Hindu BusinessLine · Devdiscourse"),
 (39,"KENYA","Esther Wanja Muthoni, once sentenced to 100 lashes in Saudi, back in Kenya Friday with her baby","People Daily · PS Sing'Oei"),
 (40,"QUAKE","M5.3 at 12:47 UTC Friday, 113 km NW of Lata, Solomon Islands, depth 10 km","USGS · EarthquakeToday"),
 (41,"CRICKET","Baroda beat Vidarbha by seven wickets, 167/3 chasing 162, face Andhra in Sunday final","Hollywoodbets · TechWordNews"),
]

def scene(d, x, y, w, h, kind, accent, big):
    sky = [(214,231,220),(198,222,214),(226,234,210),(210,226,232)][sum(map(ord,kind)) % 4]
    d.rectangle((x,y,x+w,y+h), fill=sky)
    for i in range(5):
        d.line((x, y+h-14-i*7, x+w, y+h-30-i*7), fill=(150,180,150), width=3)
    cx, cy = x+w//2, y+h//2
    if kind=="papua":
        d.polygon([(x+18,y+h-16),(cx-30,y+18),(cx+34,y+h-16)], fill=(70,110,80))
        d.polygon([(cx-8,y+h-16),(cx+58,y+30),(x+w-20,y+h-16)], fill=(46,90,66))
        for dx in (-52,-26,0,26,52): d.ellipse((cx+dx-6,y+h-34,cx+dx+6,y+h-22), fill=INK)
    elif kind in ("sarov","drone"):
        d.rectangle((cx-72,y+h-42,cx+72,y+h-14), fill=(96,104,110))
        for dx in (-48,-16,16,48): d.rectangle((cx+dx-9,y+h-58,cx+dx+9,y+h-42), fill=(70,78,86))
        d.polygon([(cx,y+8),(cx+18,y+34),(cx+44,y+30),(cx+24,y+48),(cx+34,y+70),(cx,y+56),(cx-34,y+70),(cx-24,y+48),(cx-44,y+30),(cx-18,y+34)], fill=AMBER, outline=RUST)
        if kind=="drone":
            d.line((x+24,y+20,cx-20,y+42), fill=INK, width=3); d.ellipse((x+16,y+12,x+34,y+28), fill=INK)
    elif kind=="tents":
        d.rectangle((x,y+h-30,x+w,y+h), fill=(90,140,160))
        for dx in (-86,-30,26,82):
            d.polygon([(cx+dx-26,y+h-26),(cx+dx,y+h-66),(cx+dx+26,y+h-26)], fill=(238,232,214), outline=TEAL)
        for i in range(6): d.line((x+16+i*44,y+14,x+8+i*44,y+34), fill=TEAL, width=3)
    elif kind in ("tanker","sub"):
        d.rectangle((x,y+h-34,x+w,y+h), fill=(54,110,140))
        if kind=="tanker":
            d.polygon([(cx-96,y+h-36),(cx+96,y+h-36),(cx+70,y+h-14),(cx-70,y+h-14)], fill=(40,48,56))
            d.rectangle((cx-70,y+h-56,cx+34,y+h-36), fill=RUST); d.rectangle((cx+44,y+h-72,cx+72,y+h-36), fill=CREAM)
            d.ellipse((cx-112,y+h-52,cx-88,y+h-28), fill=INK)
            for a in range(0,360,45): d.line((cx-100,y+h-40,cx-100+20*math.cos(math.radians(a)),y+h-40+20*math.sin(math.radians(a))), fill=INK, width=3)
        else:
            d.rounded_rectangle((cx-104,y+h-52,cx+104,y+h-22), radius=16, fill=(44,58,70))
            d.rectangle((cx-18,y+h-78,cx+30,y+h-50), fill=(44,58,70)); d.line((cx+6,y+h-78,cx+6,y+h-92), fill=INK, width=4)
    elif kind=="flags":
        for dx,c in ((-62,(30,70,140)),(0,(240,240,240)),(62,(180,40,50))):
            d.line((cx+dx,y+14,cx+dx,y+h-14), fill=INK, width=4)
            d.polygon([(cx+dx,y+16),(cx+dx+44,y+26),(cx+dx,y+38)], fill=c, outline=INK)
    elif kind in ("jobs","btc"):
        pts=[(x+24,y+26),(cx-52,y+40),(cx-10,y+34),(cx+34,y+58),(x+w-26,y+h-24)]
        d.line(pts, fill=RUST, width=6)
        for px,py in pts: d.ellipse((px-7,py-7,px+7,py+7), fill=INK)
        if kind=="btc":
            d.ellipse((cx-30,y+10,cx+30,y+70), fill=AMBER, outline=GOLD, width=4)
            d.text((cx-11,y+22), "B", font=F(34,True), fill=INK)
    elif kind=="bank":
        d.polygon([(cx-88,y+34),(cx,y+10),(cx+88,y+34)], fill=(120,96,60))
        for dx in (-64,-32,0,32,64): d.rectangle((cx+dx-8,y+40,cx+dx+8,y+h-24), fill=CREAM, outline=(120,96,60))
        d.rectangle((cx-92,y+h-24,cx+92,y+h-12), fill=(120,96,60))
    elif kind=="chip":
        rr(d,(cx-46,y+14,cx+46,y+h-14),10,(28,54,66))
        for i in range(-2,3):
            d.line((cx+i*18,y+4,cx+i*18,y+14), fill=INK, width=4); d.line((cx+i*18,y+h-14,cx+i*18,y+h-4), fill=INK, width=4)
            d.line((cx-60,cy+i*16,cx-46,cy+i*16), fill=INK, width=4); d.line((cx+46,cy+i*16,cx+60,cy+i*16), fill=INK, width=4)
        d.ellipse((cx-20,cy-20,cx+20,cy+20), outline=AMBER, width=5)
    elif kind=="court":
        for dx in (-70,-24,24,70): d.rectangle((cx+dx-9,y+30,cx+dx+9,y+h-20), fill=CREAM, outline=SLATE)
        d.polygon([(cx-96,y+30),(cx,y+8),(cx+96,y+30)], fill=SLATE)
        d.line((cx+40,y+h-18,cx+78,y+44), fill=(120,80,40), width=8); d.rectangle((cx+62,y+30,cx+96,y+50), fill=(90,60,30))
    elif kind=="missile":
        d.line((x+26,y+h-18,cx+30,y+26), fill=RUST, width=7)
        d.polygon([(cx+30,y+26),(cx+58,y+16),(cx+44,y+42)], fill=INK)
        d.ellipse((cx+52,y+8,cx+92,y+48), outline=AMBER, width=6)
        for a in range(0,360,45): d.line((cx+72,y+28,cx+72+34*math.cos(math.radians(a)),y+28+34*math.sin(math.radians(a))), fill=AMBER, width=4)
    f=F(30,True); tw=d.textlength(big,font=f)
    rr(d,(x+w-tw-22,y+8,x+w-8,y+48),8,accent)
    d.text((x+w-tw-15,y+12),big,font=f,fill=(255,255,255))

def fern(d,x,y,s,col):
    for a in (-52,-34,-16,4,24,44):
        r=math.radians(a); ex,ey=x+s*math.sin(r),y-s*math.cos(r)
        d.line((x,y,ex,ey),fill=col,width=4)
        for t in (0.35,0.55,0.75,0.92):
            px,py=x+(ex-x)*t,y+(ey-y)*t; ll=s*0.20*(1-t*0.55)
            d.line((px,py,px-ll,py+ll*0.35),fill=col,width=3)
            d.line((px,py,px+ll,py+ll*0.35),fill=col,width=3)

def render():
    img=Image.new("RGB",(W,H),CREAM); d=ImageDraw.Draw(img)
    # ticker strip
    d.rectangle((0,0,W,44),fill=INK)
    tick="TICKER  ◆  BTC ~$51,100 Fri snapshot  ◆  Brent ~$93  ◆  Gold ~$3,735/oz  ◆  RBI repo 6.00%  ◆  US payrolls -6,000  ◆  Sensex +0.52%  ◆  STOXX -0.25%"
    d.text((18,10),tick,font=F(19,True),fill=(255,244,200))
    # timeline strip
    d.rectangle((0,44,W,104),fill=(222,210,168))
    d.text((18,52),"TIMELINE",font=F(17,True),fill=RUST)
    d.line((150,76,1648,76),fill=FERN2,width=4)
    nodes=[(230,"1-2 DEC","Papua unrest"),(520,"THU NIGHT","Sarov blast"),(800,"THU","Hormuz 1-tanker claim"),(1110,"FRI","tolls, data, hikes"),(1440,"FRI NIGHT","Saudi intercept, 2nd")]
    for nx,when,what in nodes:
        d.ellipse((nx-9,67,nx+9,85),fill=RUST,outline=(255,255,255),width=2)
        d.text((nx-62,48),when,font=F(15,True),fill=INK)
        d.text((nx-72,84),what,font=F(14),fill=INK)
    # masthead left
    d.rectangle((0,104,820,430),fill=FERN)
    for fx in (70,740): fern(d,fx,420,150,(74,150,105))
    fern(d,470,428,110,(52,120,84))
    d.text((36,122),"THE FERN TERRACE",font=F(25,True),fill=AMBER)
    d.text((34,152),"FRIDAY",font=F(92,True,True),fill=(255,255,255))
    d.text((36,248),"4 DECEMBER 2026",font=F(58,True,True),fill=(255,244,200))
    d.text((38,320),"41 STORIES  ·  13 SCENES  ·  ONE DAY, DATED HONESTLY",font=F(21,True),fill=(220,232,216))
    block(d,38,356,"Papua toll · Sarov disclosed · Hormuz claim unverified · jobs fall, RBI hikes",F(19),750,fill=(255,255,255),lh=25)
    # map right
    mx,my,mw,mh=820,104,860,326
    d.rectangle((mx,my,mx+mw,my+mh),fill=(168,204,194))
    for i in range(1,6): d.line((mx+i*mw/6,my,mx+i*mw/6,my+mh),fill=(170,200,190),width=1)
    for i in range(1,4): d.line((mx,my+i*mh/4,mx+mw,my+i*mh/4),fill=(170,200,190),width=1)
    def P(lon,lat): return (mx+(lon+180)/360*mw,my+(78-lat)/142*mh)
    lands=[[(-168,66),(-140,70),(-110,68),(-85,66),(-70,44),(-80,30),(-98,18),(-112,30),(-125,48),(-152,60)],
           [(-78,8),(-52,-4),(-36,-12),(-48,-28),(-66,-42),(-74,-20),(-80,-4)],
           [(-10,44),(0,50),(14,55),(30,60),(28,44),(12,42),(-6,37)],
           [(-16,16),(8,32),(32,31),(44,12),(50,-12),(34,-28),(18,-34),(10,-8),(-8,4)],
           [(30,62),(70,70),(120,72),(168,66),(156,50),(132,42),(122,30),(104,8),(92,16),(78,8),(66,25),(48,29),(34,38)],
           [(113,-22),(134,-12),(150,-22),(146,-38),(124,-34),(114,-30)]]
    for poly in lands: d.polygon([P(a,b) for a,b in poly],fill=(126,168,128),outline=FERN2)
    d.text((mx+18,my+12),"WORLD MAP · PINS 1-13 = LEAD CARDS BELOW",font=F(17,True),fill=FERN)
    pins=[(1,141,-4),(2,43,55),(3,52,61),(4,34,31),(5,58,25),(6,18,50),(7,-98,39),(8,78,21),(9,-34,12),(10,-122,37),(11,127,34),(12,138,42),(13,44,20)]
    for n,lon,lat in pins:
        px,py=P(lon,lat); d.ellipse((px-15,py-15,px+15,py+15),fill=RUST,outline=(255,255,255),width=2)
        t=str(n); d.text((px-d.textlength(t,font=F(15,True))/2,py-9),t,font=F(15,True),fill=(255,255,255))
    d.text((mx+18,my+mh-30),"Papua 1 · Sarov 2 · Hormuz claim 5 · Seoul 11-12",font=F(16,True),fill=INK)
    # date check
    d.rectangle((0,430,W,522),fill=(146,58,34)); d.rectangle((0,430,W,438),fill=AMBER)
    d.text((18,444),"DATE CHECK - NOT FRIDAY NEWS (excluded or kept on its real date):",font=F(20,True),fill=(255,244,200))
    block(d,18,474,"Thu 3 Dec: Gonzalez returns to Venezuela · Carney on 2030 emissions · Kyiv mall attack (4 dead) · Nepal 3,915 missing declared dead · WMO El Nino warning · Kim Jong Un leaves China · Jensen Huang Senate testimony · Gaza 500-troop statement · Hormuz one-tanker claim (similar claim 1 Dec) · Houthi debris injures 4 · Gaza 22,500 tents figure. Sarov = Thu night, disclosed Fri. Papua unrest = 1-2 Dec, toll announced Fri.",F(17),1644,fill=(255,244,200),lh=21)

    # ALSO in the middle
    d.rectangle((0,522,W,1130),fill=(16,52,38))
    d.rectangle((0,522,W,562),fill=AMBER)
    d.text((18,530),"ALSO TODAY · 14-41 · EVERY LINE SOURCED",font=F(23,True),fill=INK)
    d.text((1180,534),"28 SHORT STORIES",font=F(18,True),fill=INK)
    cols=4; cw=(W-36-(cols-1)*14)//cols
    for i,(n,lead,txt,src) in enumerate(ALSO):
        col,row=i%cols,i//cols
        x=18+col*(cw+14); y=570+row*79
        if row%2==0: d.rectangle((x-5,y-3,x+cw+5,y+74),fill=(28,74,54))
        d.ellipse((x,y,x+30,y+30),fill=AMBER)
        t=str(n); d.text((x+15-d.textlength(t,font=F(14,True))/2,y+6),t,font=F(14,True),fill=INK)
        body=lead+" "+txt+" ("+src+")"
        block(d,x+38,y-2,body,F(16),cw-40,fill=(247,243,230),lh=19,maxlines=4)
    # terrace lead cards at the bottom, stepped rows
    d.rectangle((0,1130,W,2176),fill=(196,216,188))
    d.rectangle((0,1130,W,1170),fill=FERN)
    d.text((18,1138),"THE TERRACE OF LEADS · 1-13 · 13 SCENES",font=F(23,True),fill=(255,255,255))
    d.text((1240,1142),"CLAIMS MARKED CLAIM",font=F(18,True),fill=AMBER)
    rows=[LEADS[0:4],LEADS[4:9],LEADS[9:13]]
    offsets=[0,44,96]
    for ri,row in enumerate(rows):
        y=1182+ri*332; off=offsets[ri]
        d.rectangle((0,y+306,W,y+332),fill=[(150,190,145),(120,170,125),(92,148,105)][ri])
        avail=W-36-off-(len(row)-1)*12; cw2=avail//len(row)
        for ci,(n,tag,head,deck,src,status,kind,accent,big) in enumerate(row):
            x=18+off+ci*(cw2+12)
            rr(d,(x,y,x+cw2,y+318),12,(255,255,252),outline=(170,185,165),width=2)
            scene(d,x+6,y+6,cw2-12,88,kind,accent,big)
            d.ellipse((x+12,y+100,x+46,y+134),fill=accent)
            t=str(n); d.text((x+29-d.textlength(t,font=F(17,True))/2,y+107),t,font=F(17,True),fill=(255,255,255))
            d.text((x+54,y+104),tag,font=F(15,True),fill=accent)
            hy=block(d,x+14,y+138,head,F(23,True,True),cw2-28,lh=27,maxlines=2)
            block(d,x+14,max(hy+2,y+196),deck,F(16),cw2-28,lh=20,maxlines=5)
            d.line((x+14,y+292,x+cw2-14,y+292),fill=(200,210,195),width=2)
            d.text((x+14,y+297),src,font=F(13,True),fill=SLATE)
            sw=d.textlength(status,font=F(12,True))
            d.text((x+cw2-14-sw,y+298),status,font=F(12,True),fill=RUST if "CLAIM" in status else FERN2)
    # footer
    d.rectangle((0,2176,W,H),fill=INK)
    block(d,18,2186,"How to read this page: every story is Friday 4 December 2026 news or is labelled with its real date. Numbers keep the meaning their sources gave them; an unverified claim is marked CLAIM. Sources are printed on every card and every ALSO line.",F(17),1644,fill=(255,244,200),lh=21)
    out=os.path.join(os.path.dirname(os.path.abspath(__file__)),"entry.png")
    img.save(out,optimize=True)
    print(out,img.size,os.path.getsize(out))

if __name__=="__main__":
    render()
