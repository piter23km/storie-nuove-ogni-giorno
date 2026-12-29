import json,sys,wave,numpy as np
ep=json.load(open(sys.argv[1]));R=48000;n=ep["dur"]*R;t=np.arange(n)/R;rng=np.random.default_rng(7)
# drone + tension
a=.10*np.sin(2*np.pi*110*t)*(1+.3*np.sin(2*np.pi*.11*t))+.07*np.sin(2*np.pi*116.5*t)+.05*np.sin(2*np.pi*221.5*t)*(.5+.5*np.sin(2*np.pi*.07*t))
w=np.convolve(rng.normal(size=n),np.ones(200)/200,'same');a+=.25*w*(.5+.5*np.sin(2*np.pi*.13*t))
a*=np.interp(t,[0,1,ep["notif"]["t"]-1,ep["notif"]["end"],ep["black"]-.05,ep["black"],ep["choice"]["t"]-.2,ep["choice"]["t"]+1,ep["dur"]-.6,ep["dur"]],[.4,.7,.9,1.2,1.7,0,0,.7,.7,0])
a*=.15
def add(s,x):
    i=int(s*R);x=x[:max(0,n-i)];a[i:i+len(x)]+=x
def tone(fs,d,v,k):
    u=np.arange(int(d*R))/R;return v*sum(np.sin(2*np.pi*f*u) for f in fs)*np.exp(-k*u)*np.minimum(1,u/.004)
for m in ep["msgs"]:
    if m["who"]=="in": add(m["t"],tone([660,990],.35,.13,14))
    else:
        add(m["t"],tone([420],.15,.14,30))
        L=len(m["text"])
        for j in range(L): add(m["t"]-1.3+1.05*j/L,rng.normal(size=700)*np.exp(-np.arange(700)/90)*.07)
s=ep["notif"]["t"];add(s,tone([880,1320],.5,.13,9));add(s+.16,tone([1175],.6,.13,8))
add(ep["notif"]["end"],tone([98,104,147,311],3,.22,1.2))
h0=ep["notif"]["end"];h=h0+.3
while h<ep["black"]-.4:
    for o,v in((0,.55),(.2,.38)): add(h+o,tone([88,176],.25,v,18))
    h+=np.interp(h,[h0,ep["black"]],[1.05,.6])
for k in ep["knocks"]:
    add(k,tone([82,121,190],.4,.33,20)+rng.normal(size=int(.4*R))*np.exp(-np.arange(int(.4*R))/500)*.25)
for q,name in ep.get("sfx",[]):
    if name=="vetro":
        for j in range(26): add(q+rng.exponential(.12),tone([rng.uniform(1800,7000)],.35,.10*rng.random()+.03,rng.uniform(12,30)))
        add(q,rng.normal(size=int(.2*R))*np.exp(-np.arange(int(.2*R))/1500)*.35)
a=np.tanh(a*1.3)*.85
wave_=wave.open(sys.argv[2],"wb");wave_.setnchannels(1);wave_.setsampwidth(2);wave_.setframerate(R);wave_.writeframes((a*32767).astype("<i2").tobytes())
