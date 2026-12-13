import sys,json,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8")
for f in sys.argv[1:]:
    a=np.frombuffer(subprocess.check_output(["ffmpeg","-loglevel","error","-i",f,"-ac","1","-ar","16000","-f","f32le","-"]),np.float32)
    segs,_=m.transcribe(a,language="id",word_timestamps=True,vad_filter=False)
    W=[]
    for s in segs:
        for w in s.words: W.append([w.word.strip(),round(w.start,2),round(w.end,2)])
    json.dump(W,open(f.rsplit('.',1)[0]+'_words.json','w'),ensure_ascii=False)
    print(f,' '.join(f"{w[0]}@{w[1]}" for w in W))
