# compress + normalise mix.wav to -14 LUFS -> mixn.wav, then speech check of every line and the whole mix
cd /home/claude/work
ffmpeg -y -v error -i mix.wav -af "acompressor=threshold=-15dB:ratio=1.9:attack=8:release=160:makeup=1" -ar 48000 c2.wav
L=$(ffmpeg -hide_banner -i c2.wav -af ebur128 -f null - 2>&1 | grep "I:" | tail -1 | grep -oE "\-[0-9.]+"); G=$(python3 -c "print(round(-14-($L),2))")
ffmpeg -y -v error -i c2.wav -af "volume=${G}dB,aresample=192000,alimiter=limit=0.84:attack=3:release=60:level=disabled,aresample=48000" -ar 48000 mixn.wav
ffmpeg -hide_banner -i mixn.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +I:|LRA:|Peak:" | tail -3
python3 - <<'PY'
import json,soundfile as sf,sys; sys.path.insert(0,'.')
from asrlib import hear
a,sr=sf.read('mixn.wav'); tl=json.load(open('tl.json')); it=tl['items']
for x in it: print(x['id'],'|',' '.join(w['w'] for w in x['words']),'|',hear(a[int(max(0,x['s']-.05)*sr):int((x['e']+.1)*sr)],sr))
cut=[0]+[it[len(it)*k//3]['s']-.05 for k in (1,2)]+[tl['dur']]
for k in range(3): print(f'FULL{k+1}:',hear(a[int(cut[k]*sr):int(cut[k+1]*sr)],sr))
PY
