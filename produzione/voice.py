# uso: voice.py cartella_modelli voce cartella_out -> voce + ep01v.json con i tempi
import sys,json,re,glob,difflib,numpy as np,soundfile as sf
from stlib import *
T,sid,out=sys.argv[1],int(sys.argv[2]),sys.argv[3]
def boot():
    global k,r
    k=load(T+"/st",1);d=glob.glob(T+"/w/*")[0]
    r=s.OfflineRecognizer.from_whisper(encoder=d+"/small-encoder.int8.onnx",decoder=d+"/small-decoder.int8.onnx",tokens=d+"/small-tokens.txt",language="it",num_threads=1)
norm=lambda x:re.sub(r"[^\w]","",x.lower())
def take(x,sp):
    best=(-1,)
    y=re.sub(r"([Cc])h(?=[eéi])",lambda m:"K" if m[1]=="C" else "k",x).replace("tua","tùa")
    for j in range(6):
        a,sr=say(k,y,sid,sp-.03*(j%3),12);q=r.create_stream();q.accept_waveform(sr,np.concatenate([a,np.zeros(sr//2,np.float32)]));r.decode_stream(q)
        o=difflib.SequenceMatcher(None,norm(x),norm(q.result.text)).ratio()
        if o>best[0]:best=(o,a,sr,q.result.text)
        if o>.985:break
    print("%.2f"%best[0],x,"=>",best[3],flush=True);return best[1],best[2]
# (testo, pausa dopo, velocità)
L=[("Sono quasi le tre di notte. Ti scrive tua madre.",.9,.95),
("Ti chiede: sei tu, quello in corridoio?",.5,.95),
("Ma tu sei a letto.",.6,.92),
("Allora ti dice di chiudere la porta a chiave.",.5,.95),
("Le scrivi che ti fa paura.",.6,.95),
("Lei ti risponde: non fare rumore. Ti sente.",1.0,.88),
("Poi arriva un messaggio di papà.",.35,.95),
("I tuoi genitori sono in ospedale, dalla nonna.",.4,.95),
("E mamma ha dimenticato il telefono a casa.",.9,.92),
("Quindi, chi ti sta scrivendo?",.9,.88),
("Perché non rispondi?",.6,.88),
("Vedo la luce, sotto la porta.",.6,.85),
("E adesso, che cosa fai?",.4,.92),
("Commenta A, per aprire la porta.",.3,.95),
("Commenta B, per scrivere: chi sei?",.45,.95),
("Il prossimo episodio lo decidi tu.",1.2,.95)]
from multiprocessing import get_context
def job(l): return take(l[0],l[2])
with get_context("fork").Pool(4,initializer=boot) as P: TK=P.map(job,L,chunksize=1)
t=.25;st=[];parts=[]
for i,(x,p,sp) in enumerate(L):
    a,sr=TK[i]
    nz=np.where(np.abs(a)>.01)[0];a=a[max(0,nz[0]-600):nz[-1]+1800]
    if i==12: black=t;t+=2.0
    st.append(t);parts.append((t,a));t+=len(a)/sr+p
v=np.zeros(int(t*sr)+sr,np.float32)
for z,a in parts:
    i=int(z*sr);v[i:i+len(a)]+=a
sf.write(out+"/voice.wav",v,sr)
ep=json.load(open("ep01.json"));m=ep["msgs"]
ends=[z+len(a)/sr for z,a in parts]
tm=[1.3,ends[0]+.5,st[1]+.5,st[2]+.7,st[3]+.8,st[4]+.7,st[5]+1.0,st[10],st[11]]
for q,x in zip(m,tm): q["t"]=round(x,2)
ep["captions"]=[[0,st[1]-.1,"Sono le 02:47.\nTi scrive tua madre."],[st[9],black,"Chi ti sta\nscrivendo?"]]
ep["notif"].update(t=round(st[6]+.3,2),end=round(st[9]-.35,2))
ep["black"]=round(black,2);ep["knocks"]=[round(black+x,2) for x in(.3,.75,1.2)]
ep["choice"].update(t=round(st[12]-.1,2),cta="Commenta A o B.\nIl prossimo episodio\nlo decidi tu.")
ep["dur"]=int(np.ceil(t));json.dump(ep,open("ep01v.json","w"),ensure_ascii=False,indent=1)
print("voce",sid,"durata",ep["dur"],[round(x,1) for x in st])
