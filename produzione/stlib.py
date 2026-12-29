import sherpa_onnx as s,numpy as np
def load(d,th=2):
    f=lambda x:d+"/"+x
    return s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(supertonic=s.OfflineTtsSupertonicModelConfig(duration_predictor=f("duration_predictor.int8.onnx"),text_encoder=f("text_encoder.int8.onnx"),vector_estimator=f("vector_estimator.int8.onnx"),vocoder=f("vocoder.int8.onnx"),tts_json=f("tts.json"),unicode_indexer=f("unicode_indexer.bin"),voice_style=f("voice.bin")),num_threads=th,provider="cpu")))
def say(t,x,sid,speed,steps=16):
    g=s.GenerationConfig();g.sid=sid;g.num_steps=steps;g.speed=speed;g.extra["lang"]="it"
    a=t.generate(x,g);return np.array(a.samples,np.float32),a.sample_rate
def f0(a,sr):
    o=[]
    for i in range(0,len(a)-2048,1024):
        w=a[i:i+2048]*np.hanning(2048)
        if np.sqrt((w**2).mean())<.02: continue
        c=np.correlate(w,w,'full')[2047:];lo,hi=sr//350,min(sr//65,2047);k=lo+np.argmax(c[lo:hi])
        if c[k]>.4*c[0]:o.append(sr/k)
    return (np.median(o),12*np.log2(np.percentile(o,85)/np.percentile(o,15))) if o else (0,0)
