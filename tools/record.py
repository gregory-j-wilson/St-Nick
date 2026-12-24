"""Record every story, the host's links and the sign-off. Usage: record.py PART OF"""
import sys,os,numpy as np,soundfile as sf,onnxruntime as ort
from kokoro_onnx import Kokoro
from stories import *
M=os.environ.get('KOKORO_DIR','.')+'/'
o=ort.SessionOptions();o.intra_op_num_threads=1
k=Kokoro.from_session(ort.InferenceSession(M+'kokoro-v1.0.onnx',o),M+'voices-v1.0.bin')
HOST='bm_george'
jobs=[('intro',INTRO,HOST),('outro',OUTRO,HOST)]+[(f'break{n}',b[2],HOST) for n,b in BREAKS.items()]
jobs+=[(f'story{i+1:02}',s[0]+'.\n'+s[5],'am_michael' if i%2 else 'af_heart') for i,s in enumerate(ST)]
os.makedirs('wav',exist_ok=True)
for name,text,voice in jobs[int(sys.argv[1])::int(sys.argv[2])]:
    out=[]
    for p in text.split('\n'):
        a,sr=k.create(p.strip(),voice=voice,speed=.96,lang='en-gb' if voice==HOST else 'en-us')
        out+=[a,np.zeros(int(sr*.5),np.float32)]
    sf.write(f'wav/{name}.wav',np.concatenate(out),sr)
