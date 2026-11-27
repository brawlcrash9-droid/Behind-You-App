import pygame as g,random as r,math as m,sys,os
import threading, urllib.request, json, time
URL = "https://behind-you-server.onrender.com"
def chiama_server(percorso, dati=None):
    try:
        if dati is None: req = urllib.request.Request(URL+percorso)
        else:
            data = json.dumps(dati).encode()
            req = urllib.request.Request(URL+percorso, data=data, headers={"Content-Type":"application/json"})
        with urllib.request.urlopen(req, timeout=3) as resp:
            return json.loads(resp.read().decode())
    except: return None
def manda_online(x,y): chiama_server("/pos", {"x":x,"y":y})
BASE=os.path.dirname(os.path.abspath(__file__))
def trova(cartella,nome):
    for base in [BASE, os.getcwd(), os.path.join(BASE,"Game"), os.path.join(os.getcwd(),"Game")]:
        p=os.path.join(base,cartella,nome)
        if os.path.exists(p): return p
    return os.path.join(BASE,cartella,nome)
g.init();g.mixer.init(frequency=44100,size=-16,channels=2,buffer=512)
W,H=1920,1080;s=g.display.set_mode([W,H]);c=g.time.Clock()
a=g.font.SysFont(None,32,bold=True);b=g.font.SysFont(None,42,bold=True);d=g.font.SysFont(None,130,bold=True);e=g.font.SysFont(None,160,bold=True)
st="menu";prev_st="";jx=220;jy=880;kx=220;ky=880;vx=vy=0;on=False
B1=g.Rect(760,750,400,110);B_AMICO=g.Rect(620,900,680,110);B2=g.Rect(700,800,520,110)
BK=g.Rect(1650,880,220,130);BT=g.Rect(1650,880,220,130);BR=g.Rect(1650,700,220,110);BV=g.Rect(700,900,520,110)
B_CREA=g.Rect(600,300,720,110);B_UNISCITI=g.Rect(600,450,720,110);B_CODICE=g.Rect(600,600,720,90)
B_START=g.Rect(700,850,520,110);B_INDIETRO=g.Rect(50,50,250,70)
B_CONFERMA_NOME=g.Rect(700,750,520,110)
# NOME + STANZA
nome_giocatore="";stanza_mia="";codice_inserito="";modalita="solo";msg_stanza="";giocatori_stanza=[];sono_admin=False;ultimo_poll=0
def carica(nome):
    for cart in ["Images",""]:
        p=trova(cart,nome)
        try: return g.transform.scale(g.image.load(p),[W,H])
        except: pass
    return None
def carica_pic(nome,dim):
    for cart in ["Images",""]:
        p=trova(cart,nome)
        try: return g.transform.scale(g.image.load(p),[dim,dim])
        except: pass
    return None
def carica_suono(nomi):
    if isinstance(nomi,str): nomi=[nomi]
    for nome in nomi:
        p=trova("Audio",nome)
        try: snd=g.mixer.Sound(p);snd.set_volume(1.0);return snd
        except: pass
    return None
img=carica("menu.jpg");vittoria_img=carica("victory.jpg") or carica("Victory.jpg");sconfitta_img=carica("defeat.jpg") or carica("Defeat.jpg")
mappa=None
for p in [trova("Images","mappa.jpg"),trova("","mappa.jpg")]:
 try: mappa=g.transform.scale(g.image.load(p),[3000,2000]);break
 except: pass
suono_task=carica_suono("Task.mp3");suono_vittoria=carica_suono(["Vittoria.mp3","vittoria.mp3"]);suono_sconfitta=carica_suono(["Sconfitta.mp3","Sconfiita.mp3","sconfitta.mp3"])
MURI=[[0,0,3000,90],[0,1910,3000,90],[0,0,80,2000],[2920,0,80,2000],[80,90,320,280],[450,90,320,280],[850,90,320,280],[1250,90,320,280],[1650,90,350,280],[2050,90,150,280],[1650,370,550,220],[650,600,550,180],[1250,600,550,180],[0,850,220,450],[0,1350,220,560],[600,1400,400,180],[1150,1550,500,150],[1800,850,250,550],[2300,850,350,250],[2300,1250,350,300],[2300,1250,700,750],[2250,100,750,80],[2250,850,750,80],[1650,800,550,80],[2250,0,750,180],[650,850,350,250],[1100,850,350,150]]
def tocca_muro(x,y):
 for wx,wy,ww,wh in MURI:
  if wx+15<x<wx+ww-15 and wy+15<y<wy+wh-15:return True
 return False
def muovi(p,dx,dy):
 nx=p[3]+dx;ny=p[4]+dy
 if not tocca_muro(nx,p[4]):p[3]=nx
 if not tocca_muro(p[3],ny):p[4]=ny
 p[3]=max(100,min(2900,p[3]));p[4]=max(100,min(1900,p[4]))
def inizia_partita():
    global pl,me,tk,ft,cool,hk,vs,rs,bc,spec,prev_st,st
    k=r.choice([True,False])
    pl=[["TU",[255,200,160],[0,150,200],1500,1000,True,True,k,0,0,0,0],["Lupo",[240,190,140],[200,80,80],600,600,True,False,not k,0,0,0,0],["Volpe",[255,220,180],[80,200,80],2400,600,True,False,False,0,0,0,0],["Orso",[180,130,90],[150,100,200],600,1500,True,False,False,0,0,0,0]]
    me=pl[0]
    # Se hai scelto il nome, mettilo sul tuo personaggio
    if nome_giocatore: me[0]=nome_giocatore
    tk=[["CABLAGGI",1400,1700,False],["MEDBAY",2100,1100,False],["DATI",300,1100,False]];ft=0;cool=0;hk=False;vs=-1;rs=0;bc=0;spec=0;prev_st="";st="ruolo"
pl=[];me=None;tk=[];ft=0;cool=0;msg="";mt=0;hk=False;vs=-1;vr="";rs=0;bc=0;cx=cy=0;run=True;spec=0
confetti=[]
for i in range(120):
 col=r.choice([[255,0,0],[0,255,0],[0,0,255],[255,211,42],[255,0,255],[0,255,255]]);confetti.append([r.randint(0,1920),r.randint(-800,0),col,r.randint(4,12),r.randint(3,8)])
foto={}
for nome in ["TU","Lupo","Volpe","Orso"]: foto[nome]=carica_pic(nome.lower()+".jpg",80)
frame=0
LETTERE="ABCDEFGHIJKLMNOPQRSTUVWXYZ"
while run:
 for ev in g.event.get():
  if ev.type==g.QUIT: run=False
  if ev.type==g.MOUSEBUTTONDOWN:
   mx,my=ev.pos
   if st=="gioco" and me and not me[5]:
    vivi=[p for p in pl if p[5]]
    for i,p in enumerate(vivi):
     if g.Rect(20+i*220,70,200,50).collidepoint([mx,my]):spec=i
   if st=="menu" and B1.collidepoint([mx,my]): modalita="solo";nome_giocatore="TU";inizia_partita()
   if st=="menu" and B_AMICO.collidepoint([mx,my]): modalita="amico";nome_giocatore="";codice_inserito="";st="nome"
   # SCHERMATA NOME - tastiera lettere a schermo
   if st=="nome":
    if B_INDIETRO.collidepoint([mx,my]): st="menu"
    if B_CONFERMA_NOME.collidepoint([mx,my]) and len(nome_giocatore)>=2:
        st="amico"
    # lettere
    for idx,ch in enumerate(LETTERE):
        rx=150+(idx%13)*140;ry=350+(idx//13)*90
        if g.Rect(rx,ry,120,70).collidepoint([mx,my]):
            if len(nome_giocatore)<10: nome_giocatore+=ch
    if g.Rect(150,540,200,70).collidepoint([mx,my]): nome_giocatore=nome_giocatore[:-1]
    if g.Rect(370,540,200,70).collidepoint([mx,my]): nome_giocatore=""
   if st=="amico":
    if B_INDIETRO.collidepoint([mx,my]): st="nome"
    if B_CREA.collidepoint([mx,my]):
        msg_stanza="Creo stanza..."
        ris=chiama_server("/crea",{"nome":nome_giocatore})
        if ris and ris.get("ok"):
            stanza_mia=ris["codice"];giocatori_stanza=ris.get("giocatori",[]);sono_admin=True;st="attesa"
        else: msg_stanza="Errore server"
    if B_UNISCITI.collidepoint([mx,my]) and codice_inserito!="":
        ris=chiama_server("/unisciti",{"codice":codice_inserito,"nome":nome_giocatore})
        if ris and ris.get("ok"):
            stanza_mia=codice_inserito;giocatori_stanza=ris.get("giocatori",[]);sono_admin=(ris.get("admin")==nome_giocatore);st="attesa"
        else: msg_stanza="Stanza non trovata!"
    for i in range(10):
        rx=650+(i%5)*130;ry=730+(i//5)*90
        if g.Rect(rx,ry,110,70).collidepoint([mx,my]):
            if len(codice_inserito)<4: codice_inserito+=str(i)
    if g.Rect(1300,730,150,160).collidepoint([mx,my]): codice_inserito=codice_inserito[:-1]
   if st=="attesa":
    if B_INDIETRO.collidepoint([mx,my]): st="amico"
    if sono_admin and B_START.collidepoint([mx,my]):
        chiama_server("/inizia",{"codice":stanza_mia});inizia_partita()
   if st=="ruolo" and B2.collidepoint([mx,my]): st="gioco"
   if st=="gioco" and me[5]:
    if m.hypot(mx-jx,my-jy)<90:on=True
    if BK.collidepoint([mx,my]) and me[7] and me[8]<=0 and cool<=0:
     for p in pl:
      if not p[6] and p[5] and m.hypot(p[3]-me[3],p[4]-me[4])<380: p[5]=False;cool=300;hk=True;msg="HAI UCCISO";mt=150
    if BT.collidepoint([mx,my]) and not me[7] and me[8]<=0:
     for t in tk:
      if not t[3] and m.hypot(t[1]-me[3],t[2]-me[4])<180: t[3]=True;ft+=1;msg="TASK FATTA";mt=120;suono_task.play() if suono_task else None
    if BR.collidepoint([mx,my]):
     if any(not p[5] for p in pl): vs=-1;st="voto"
     else: msg="NESSUN CADAVERE";mt=120
   if st=="voto":
    i=0
    for p in pl:
     if p[5]:
      if g.Rect(600,220+i*120,720,90).collidepoint([mx,my]):vs=i
      i+=1
    if BV.collidepoint([mx,my]) and vs>=0:
     v=[p for p in pl if p[5]];x=v[vs];x[8]=3600;vr="HAI VOTATO IL KILLER" if x[7] else "ERA INNOCENTE";rs=180;st="risultato"
  if ev.type==g.MOUSEBUTTONUP: on=False;vx=vy=0;kx=jx;ky=jy
  if ev.type==g.MOUSEMOTION and on and st=="gioco" and me[5]:
   dx=ev.pos[0]-jx;dy=ev.pos[1]-jy;dd=m.hypot(dx,dy)
   if dd>70:dx=dx/dd*70;dy=dy/dd*70
   kx=jx+dx;ky=jy+dy;vx=dx/70;vy=dy/70
 # POLLING LOBBY - aggiorna giocatori ogni 1 secondo, e se admin ha premuto START parte per tutti
 if st=="attesa":
    if time.time()-ultimo_poll>1:
        ultimo_poll=time.time()
        ris=chiama_server(f"/stanza/{stanza_mia}")
        if ris and ris.get("ok"):
            giocatori_stanza=ris.get("giocatori",[])
            if ris.get("iniziata") and not sono_admin:
                inizia_partita()
 if st=="gioco":
  cool=max(0,cool-1);mt=max(0,mt-1);bc=max(0,bc-1)
  for p in pl:p[8]=max(0,p[8]-1)
  if me[5] and me[8]<=0: muovi(me,vx*4.2,vy*4.2)
  frame+=1
  if frame%30==0 and me: threading.Thread(target=manda_online,args=(me[3],me[4]),daemon=True).start()
  for p in pl:
   if not p[6] and p[5] and p[8]<=0:
    if p[7]:
     v=None;md=9999
     for q in pl:
      if not q[7] and q[5]:
       dd=m.hypot(q[3]-p[3],q[4]-p[4])
       if dd<md:md=dd;v=q
     if v:
      dx=v[3]-p[3];dy=v[4]-p[4];dd=m.hypot(dx,dy)
      if dd>1:muovi(p,dx/dd*3.0,dy/dd*3.0)
      if dd<250 and bc<=0:v[5]=False;hk=True;bc=300;msg="KILLER HA UCCISO";mt=150
    else:
     kl=None
     for q in pl:
      if q[7] and q[5]:kl=q
     sc=False
     if kl and m.hypot(kl[3]-p[3],kl[4]-p[4])<400:
      sc=True;dx=p[3]-kl[3];dy=p[4]-kl[4];dd=m.hypot(dx,dy)
      if dd>1:muovi(p,dx/dd*3.0,dy/dd*3.0)
     if not sc:
      tv=None;md=9999
      for t in tk:
       if not t[3]:
        dd=m.hypot(t[1]-p[3],t[2]-p[4])
        if dd<md:md=dd;tv=t
      if tv:
       dx=tv[1]-p[3];dy=tv[2]-p[4];dd=m.hypot(dx,dy)
       if dd>1:muovi(p,dx/dd*3.0,dy/dd*3.0)
       if dd<100:
        p[10]+=1
        if p[10]>120:tv[3]=True;ft+=1;p[10]=0
  if me and not me[5]:
   vivi=[p for p in pl if p[5]]
   if vivi:
    if spec>=len(vivi):spec=0
    target=vivi[spec];cx+=(target[3]-960-cx)*.12;cy+=(target[4]-540-cy)*.12
  else: cx+=(me[3]-960-cx)*.12;cy+=(me[4]-540-cy)*.12
  cx=max(0,min(1080,cx));cy=max(0,min(920,cy))
  if ft>=3 and not me[7]:st="vinto"
  if sum(p[5] for p in pl)<=1:st="vinto" if me[7] else "perso" if not me[5] else st
 if st!=prev_st:
  if st=="vinto" and suono_vittoria: suono_vittoria.play()
  if st=="perso" and suono_sconfitta: suono_sconfitta.play()
  prev_st=st
 if st=="risultato":
  rs-=1
  if rs<=0:st="gioco"
 if st=="menu":
  if img!=None:s.blit(img,[0,0])
  else:s.fill([15,15,25]);s.blit(d.render("BEHIND YOU",True,[255,40,40]),[550,200])
  g.draw.rect(s,[255,40,80],B1);g.draw.rect(s,[255,255,255],B1,5);s.blit(b.render("GIOCA",True,[255,255,255]),[870,785])
  g.draw.rect(s,[0,180,255],B_AMICO);g.draw.rect(s,[255,255,255],B_AMICO,5);s.blit(b.render("GIOCA CON UN AMICO",True,[255,255,255]),[670,935])
 if st=="nome":
  s.fill([20,20,40]);s.blit(d.render("SCEGLI IL NOME",True,[255,255,255]),[300,80])
  g.draw.rect(s,[255,255,255],[500,200,920,100]);s.blit(b.render(nome_giocatore if nome_giocatore else "TOCCA LE LETTERE",True,[0,0,0] if nome_giocatore else [150,150,150]),[550,230])
  for idx,ch in enumerate(LETTERE):
      rx=150+(idx%13)*140;ry=350+(idx//13)*90
      g.draw.rect(s,[60,60,90],[rx,ry,120,70]);s.blit(b.render(ch,True,[255,255,255]),[rx+45,ry+15])
  g.draw.rect(s,[255,0,0],[150,540,200,70]);s.blit(b.render("CANC",True,[255,255,255]),[180,560])
  g.draw.rect(s,[255,180,0],[370,540,200,70]);s.blit(b.render("PULISCI",True,[0,0,0]),[390,560])
  g.draw.rect(s,[0,200,100],B_CONFERMA_NOME);s.blit(b.render("CONFERMA NOME",True,[255,255,255]),[750,785])
  g.draw.rect(s,[80,80,80],B_INDIETRO);s.blit(a.render("INDIETRO",True,[255,255,255]),[80,70])
  if len(nome_giocatore)<2: s.blit(a.render("Scrivi almeno 2 lettere",True,[255,211,42]),[750,900])
 if st=="amico":
  s.fill([20,20,40]);s.blit(b.render("Ciao "+nome_giocatore,True,[0,255,120]),[700,120])
  s.blit(d.render("GIOCA CON UN AMICO",True,[0,180,255]),[250,150])
  g.draw.rect(s,[0,200,100],B_CREA);s.blit(b.render("CREA STANZA",True,[255,255,255]),[800,335])
  g.draw.rect(s,[255,180,0],B_CODICE);s.blit(b.render("CODICE: "+codice_inserito if codice_inserito else "CODICE: ____",True,[0,0,0] if codice_inserito else [255,255,255]),[650,630])
  g.draw.rect(s,[255,40,80],B_UNISCITI);s.blit(b.render("UNISCITI A STANZA",True,[255,255,255]),[760,485])
  g.draw.rect(s,[80,80,80],B_INDIETRO);s.blit(a.render("INDIETRO",True,[255,255,255]),[80,70])
  for i in range(10):
      rx=650+(i%5)*130;ry=730+(i//5)*90
      g.draw.rect(s,[255,255,255],[rx,ry,110,70]);s.blit(b.render(str(i),True,[0,0,0]),[rx+40,ry+15])
  g.draw.rect(s,[255,0,0],[1300,730,150,160]);s.blit(b.render("CANC",True,[255,255,255]),[1320,795])
  if msg_stanza: s.blit(b.render(msg_stanza,True,[255,211,42]),[700,930])
 if st=="attesa":
  # LOBBY - stessa ambientazione del menu
  if img!=None: s.blit(img,[0,0])
  else: s.fill([20,40,20])
  g.draw.rect(s,[0,0,0,180],[300,100,1320,880])
  s.blit(d.render("LOBBY",True,[255,255,255]),[750,120])
  s.blit(b.render("STANZA: "+stanza_mia,True,[0,255,120]),[700,250])
  s.blit(b.render("Sei: "+nome_giocatore + (" (ADMIN)" if sono_admin else ""),True,[255,211,42]),[700,310])
  s.blit(b.render(f"Giocatori in lobby: {len(giocatori_stanza)}",True,[255,255,255]),[700,360])
  for i,nm in enumerate(giocatori_stanza):
      y=410+i*60
      g.draw.rect(s,[0,200,100] if nm==nome_giocatore else [60,60,90],[600,y,720,50])
      s.blit(b.render(nm + (" - TU" if nm==nome_giocatore else ""),True,[255,255,255]),[620,y+5])
  if sono_admin:
      g.draw.rect(s,[0,200,100],B_START);s.blit(b.render("START - INIZIA",True,[255,255,255]),[760,885])
      s.blit(a.render("Sei l'admin, quando sei pronto premi START",True,[255,255,255]),[650,970])
  else:
      s.blit(b.render("Aspetta che l'admin prema START...",True,[255,211,42]),[620,885])
  g.draw.rect(s,[80,80,80],B_INDIETRO);s.blit(a.render("ESCI",True,[255,255,255]),[100,70])
 if st=="ruolo":
  s.fill([20,0,0] if me[7] else [10,30,20]);s.blit(e.render("KILLER" if me[7] else "UMANO",True,[255,30,30] if me[7] else [0,255,120]),[650,150]);s.blit(b.render("Killa tutti" if me[7] else "Fai le Task e scappa",True,[255,255,255]),[550,400] if me[7] else [700,400]);g.draw.rect(s,[255,255,255],B2);s.blit(b.render("GIOCA",True,[0,0,0]),[890,830])
 if st=="gioco":
  if mappa!=None:s.blit(mappa,[-cx,-cy])
  else:s.fill([20,20,30])
  for t in tk:
   tx=t[1]-cx;ty=t[2]-cy;g.draw.circle(s,[255,211,42] if not t[3] else [0,255,120],[int(tx),int(ty)],32);s.blit(a.render(t[0],True,[255,255,255]),[tx-60,ty+40])
  for p in pl:
   sx=p[3]-cx;sy=p[4]-cy;mm=p[7] and (p[6] or (not me[5] and hk))
   if p[5]:
    if mm:g.draw.circle(s,[30,0,0],[int(sx),int(sy-30)],42);g.draw.circle(s,[255,0,0],[int(sx-15),int(sy-38)],10);g.draw.circle(s,[255,0,0],[int(sx+15),int(sy-38)],10)
    elif foto.get("TU" if p[0]==nome_giocatore else p[0])!=None: s.blit(foto.get("TU" if p[0]==nome_giocatore else p[0]),[sx-40,sy-80])
    else:g.draw.circle(s,p[1],[int(sx),int(sy-42)],27);g.draw.rect(s,p[2],[sx-24,sy-12,48,50])
    s.blit(a.render(p[0],True,[255,255,255]),[sx-25,sy-95])
    if p[8]>0:
     sec=p[8]//60+1;s.blit(a.render("BLOCCATO "+str(sec)+"s",True,[0,200,255]),[sx-50,sy-128])
   else:
    if foto.get("TU")!=None and p[0]==nome_giocatore: s.blit(foto["TU"],[sx-40,sy-80])
    elif foto.get(p[0])!=None: s.blit(foto[p[0]],[sx-40,sy-80])
    s.blit(a.render("MORTO",True,[200,200,255]),[sx-35,sy-85])
  g.draw.rect(s,[0,0,0],[0,0,W,70])
  if me and not me[5]:
   vivi=[p for p in pl if p[5]]
   if vivi:
    if spec>=len(vivi):spec=0
    s.blit(b.render("Stai Visualizzando : "+vivi[spec][0],True,[255,211,42]),[20,12])
    for i,p in enumerate(vivi):
     g.draw.rect(s,[255,211,42] if i==spec else [80,80,80],[20+i*220,70,200,50]);s.blit(a.render(p[0],True,[0,0,0] if i==spec else [255,255,255]),[35+i*220,82])
  else: s.blit(b.render("TU SEI IL KILLER" if me[7] else "UMANO SCAPPA",True,[255,50,50] if me[7] else [0,255,120]),[20,12])
  s.blit(a.render("TASK "+str(ft)+"/3",True,[255,211,42]),[1000,18])
  if modalita=="amico": s.blit(a.render("STANZA "+stanza_mia+" | "+nome_giocatore,True,[0,255,255]),[1250,50])
  if me[8]>0:s.blit(a.render("TU BLOCCATO "+str(me[8]//60+1)+"s",True,[0,200,255]),[1250,18])
  if me[5]:
   g.draw.circle(s,[80,80,100],[jx,jy],90);g.draw.circle(s,[255,255,255],[int(kx),int(ky)],42)
   if me[7]:g.draw.rect(s,[80,80,80] if me[8]>0 else [255,30,30] if cool<=0 else [100,100,100],BK);s.blit(b.render("BLOCCATO" if me[8]>0 else "KILL" if cool<=0 else "WAIT "+str(cool//60),True,[255,255,255]),[1680,920] if me[8]>0 else [1720,920] if cool<=0 else [1730,925])
   else:g.draw.rect(s,[80,80,80] if me[8]>0 else [255,211,42],BT);s.blit(b.render("BLOCCATO" if me[8]>0 else "TASK",True,[255,255,255] if me[8]>0 else [0,0,0]),[1680,920] if me[8]>0 else [1720,920])
   g.draw.rect(s,[255,255,255],BR);s.blit(a.render("REPORT",True,[0,0,0]),[1700,740])
  if mt>0:s.blit(b.render(msg,True,[255,211,42]),[750,100])
 if st=="voto":
  s.fill([20,20,40]);s.blit(d.render("VOTAZIONE",True,[255,211,42]),[600,20]);i=0
  for p in pl:
   if p[5]:
    y=220+i*120;g.draw.rect(s,[255,211,42] if vs==i else [60,60,80],[600,y,720,90]);s.blit(b.render(p[0],True,[255,255,255]),[700,y+20]);i+=1
  g.draw.rect(s,[255,30,30],BV);s.blit(b.render("BLOCCA PER 60 SEC",True,[255,255,255]),[760,930])
 if st=="risultato":s.fill([20,0,0]);s.blit(b.render(vr,True,[255,255,255]),[350,400])
 if st=="vinto":
  if vittoria_img!=None:s.blit(vittoria_img,[0,0])
  else:s.fill([10,50,25])
  for cf in confetti:
   cf[1]+=cf[4]
   if cf[1]>1080:cf[1]=-20;cf[0]=r.randint(0,1920)
   g.draw.rect(s,cf[2],[cf[0],cf[1],cf[3],cf[3]])
  s.blit(d.render("HAI VINTO",True,[0,255,120]),[550,400]);s.blit(b.render("L'IMPOSTORE HA PERSO" if not me[7] else "HAI UCCISO TUTTI",True,[255,255,255]),[650,600])
 if st=="perso":
  if sconfitta_img!=None:s.blit(sconfitta_img,[0,0])
  else:s.fill([60,0,0])
  s.blit(d.render("TI HA TROVATO",True,[255,30,30]),[400,400]);s.blit(b.render("IL KILLER HA VINTO",True,[255,255,255]),[700,600])
 g.display.flip();c.tick(60)
g.quit();sys.exit()