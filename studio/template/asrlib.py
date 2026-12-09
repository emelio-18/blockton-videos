import sherpa_onnx,numpy as np
from scipy.signal import resample_poly
d='/home/claude/models/asr/sherpa-onnx-whisper-base.en/base.en'
R=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'-encoder.int8.onnx',decoder=d+'-decoder.int8.onnx',tokens=d+'-tokens.txt',language='en')
def hear(x,sr):
    x=x if x.ndim==1 else x.mean(1); g=np.gcd(16000,sr); x=resample_poly(x,16000//g,sr//g).astype('float32'); x=np.concatenate([np.zeros(3200,'f4'),x,np.zeros(3200,'f4')]); s=R.create_stream(); s.accept_waveform(16000,x); R.decode_stream(s); return s.result.text.strip()
