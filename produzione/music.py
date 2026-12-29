# uso: music.py episodio.json uscita.wav  -> musica originale (carillon + archi + basso), nessun brano di terzi
import json,sys,numpy as np,soundfile as sf
ep=json.load(open(sys.argv[1]));R=48000;D=ep["dur"];n=D*R;t=np.arange(n)/R;rng=np.random.default_rng(3+abs(ep.get('tono',0)))
N,B,C=ep["notif"]["t"],ep["black"],ep["choice"]["t"]
K=ep.get("tono",0);hz=lambda m:440*2**((m+K-69)/12)
dry=np.zeros((n,2));pad=np.zeros((n,2))
def put(buf,s,x,p,v):
    i=max(0,int(s*R))

    if i>=n:return
    x=x[:max(0,n-i)];buf[i:i+len(x),0]+=x*v*(1-p);buf[i:i+len(x),1]+=x*v*p
def bell(m,d=3.2):
    u=np.arange(int(d*R))/R;f=hz(m)
    return (np.sin(2*np.pi*f*u)*np.exp(-2*u)+.35*np.sin(2*np.pi*f*2.76*u)*np.exp(-5*u)+.12*np.sin(2*np.pi*f*5.4*u)*np.exp(-11*u))*np.minimum(1,u/.003)
def string(m,d):
    u=np.arange(int(d*R))/R;x=0
    for c in(-.09,0,.08):
        f=hz(m+c);ph=rng.random()*6.28
        for h in range(1,7): x=x+np.sin(2*np.pi*f*h*u+ph*h+.15*np.sin(2*np.pi*4.6*u))/h**1.7
    return x*np.minimum(1,u/1.4)*np.minimum(1,(d-u)/1.4)
BT=.62;BAR=BT*6
# La minore, Fa, Re minore, Mi: melodia in 6/8
ch=[(45,57,60,64),(41,57,60,65),(38,57,62,65),(40,56,59,64)]
ml=[[76,72,69,71,72,None],[77,72,69,None,72,71],[74,69,65,69,74,None],[71,68,64,None,68,71]]
if K: ml=[ml[i][::-1] for i in(0,1,2,3)] # variante della melodia
b=0
while b*BAR<D:
    s=b*BAR;c=ch[b%4];late=s>=N
    for j,m in enumerate(c): put(pad,s,string(m,BAR+1.3),.3+.13*j,.055 if j else .11)
    if late: put(pad,s,string(c[2]+13 if b%2 else c[1]+12,BAR+1.3),.75,.02) # tensione
    for k,m in enumerate(ml[b%4]):
        if m and s+k*BT+.1<D and not(late and k%2): put(dry,s+k*BT+rng.normal()*.012,bell(m),.35+.3*rng.random(),.13)
    b+=1
# riverbero
L=int(2.8*R);u=np.arange(L)/R
def conv(x):
    M=2**int(np.ceil(np.log2(n+L)));o=np.zeros_like(x)
    for c in(0,1):
        ir=rng.normal(size=L)*np.exp(-2.3*u);ir=np.convolve(ir,np.ones(6)/6,'same');ir/=np.sqrt((ir**2).sum())
        o[:,c]=np.fft.irfft(np.fft.rfft(x[:,c],M)*np.fft.rfft(ir,M),M)[:n]
    return o
mel=dry*.8+conv(dry)*.7
env=lambda x,y:np.interp(t,x,y)[:,None]
# silenzio improvviso sul nero, poi riparte sulla scelta
cut=env([0,B-.05,B,C-.1,C+1.2,D-1.2,D],[1,1,0,0,.9,.9,0])
out=(mel*env([0,N-1,N+.3,B,C,D],[1,1,.55,.5,1,1])+(pad+conv(pad)*.4)*env([0,3,N,B,C,D],[.6,.8,1,1.6,.8,.8]))*cut
out/=np.abs(out).max()/.8;sf.write(sys.argv[2],out.astype(np.float32),R)
