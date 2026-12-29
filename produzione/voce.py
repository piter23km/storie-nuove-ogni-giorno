# uso: voce.py modelli episodi/epNN.json cartella_out [voce=6]  -> voce.wav + tempi.json
import sys,os,hashlib,json,re,glob,difflib,numpy as np,soundfile as sf
from multiprocessing import get_context
from stlib import *
T,src,out=sys.argv[1:4];sid=int(sys.argv[4]) if len(sys.argv)>4 else 6
norm=lambda x:re.sub(r"[^\w]","",x.lower())
def boot():
    global k,r
    k=load(T+"/st",1);d=glob.glob(T+"/w/*")[0]
    r=s.OfflineRecognizer.from_whisper(encoder=d+"/small-encoder.int8.onnx",decoder=d+"/small-decoder.int8.onnx",tokens=d+"/small-tokens.txt",language="it",num_threads=1)
def take(l):
    x=l["say"];C=out+"/"+hashlib.md5(f"{x}|{l.get('v',.95)}|{sid}".encode()).hexdigest()+".wav"
    if os.path.exists(C): return sf.read(C,dtype="float32")
    best=(-1,);y=re.sub(r"([Cc])h(?=[eéi])",lambda m:"K" if m[1]=="C" else "k",x).replace("tua","tùa")
    for j in range(5):
        a,sr=say(k,y,sid,l.get("v",.95)-.03*(j%3),12);q=r.create_stream();q.accept_waveform(sr,np.concatenate([a,np.zeros(sr//2,np.float32)]));r.decode_stream(q)
        o=difflib.SequenceMatcher(None,norm(x),norm(q.result.text)).ratio()
        if o>best[0]:best=(o,a,sr,q.result.text)
        if o>.97:break
    print("%.2f"%best[0],x,"=>",best[3],flush=True);sf.write(C,best[1],best[2]);return best[1],best[2]
if __name__=="__main__":
    ep=json.load(open(src));L=ep.pop("lines")
    with get_context("fork").Pool(4,initializer=boot) as P: TK=P.map(take,L,chunksize=1)
    sr=TK[0][1];t=.25;parts=[];msgs=[];caps=[];sfx=[]
    for l,(a,_) in zip(L,TK):
        z=np.where(np.abs(a)>.01)[0];a=a[max(0,z[0]-600):z[-1]+1800]
        if l.get("scelta"): ep["black"]=round(t,2);t+=2.0;ep["choice"]["t"]=round(t-.1,2)
        st,en=t,t+len(a)/sr;parts.append((st,a))
        if "in" in l: msgs.append({"t":round(max(1.3,st) if not msgs else st+.05,2),"who":"in","text":l["in"]})
        if "out" in l: msgs.append({"t":round(max(en-.3,msgs[-1]["t"]+1.5 if msgs else 0),2),"who":"out","text":l["out"]})
        if l.get("notif"): ep["notif"].update(t=round(st+.3,2),end=round(en+l["p"]-.25,2))
        if "cap" in l: caps.append([0 if not caps else round(st,2),None,l["cap"]])
        if "sfx" in l: sfx.append([round(en+.5,2),l["sfx"]])
        t=en+l["p"]
    if caps: caps[0][1]=4.6
    for c in caps[1:]: c[1]=ep["black"]
    ep.setdefault("notif",{"t":ep["black"]*.55,"end":ep["black"]*.55,"from":"","text":""})
    ep.update(dur=int(np.ceil(t)),msgs=msgs,captions=caps,sfx=sfx,knocks=[] if ep.get("senza_colpi") else [round(ep["black"]+x,2) for x in(.3,.75,1.2)])
    v=np.zeros(ep["dur"]*sr+sr,np.float32)
    for z,a in parts:
        i=int(z*sr);v[i:i+len(a)]+=a
    sf.write(out+"/voce.wav",v,sr);json.dump(ep,open(out+"/tempi.json","w"),ensure_ascii=False,indent=1);print("durata",ep["dur"])
