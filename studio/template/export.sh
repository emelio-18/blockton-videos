# usage: bash export.sh NAME   -> NAME.mp4 (grade + captions + audio), then automatic checks and a contact sheet
cd /home/claude/work; OUT=$1.mp4; DUR=$(python3 -c "import json;print(json.load(open('tl.json'))['dur'])")
python3 -c "import os,json;nf=round(json.load(open('tl.json'))['dur']*30);b=[i for i in range(nf) if not os.path.exists(f'frames/{i:04d}.png') or os.path.getsize(f'frames/{i:04d}.png')<400000];print('missing/small frames:',b)"
ffmpeg -y -v error -framerate 30 -i frames/%04d.png -i mixn.wav -filter_complex "[0:v]format=gbrp,split[a][b];[b]gblur=sigma=14,curves=all='0/0 0.65/0.08 1/0.55'[gl];[a][gl]blend=all_mode=screen:all_opacity=0.24,scale=out_color_matrix=bt709:out_range=tv,format=yuv444p,eq=saturation=1.08:contrast=1.02:gamma=1.07,vignette=PI/11,ass=cap.ass:fontsdir=capfont,format=yuv420p[v]" -map "[v]" -map 1:a -c:v libx264 -preset slow -crf 18 -profile:v high -r 30 -color_range tv -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -t $DUR -movflags +faststart $OUT || exit 1
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height -of compact $OUT
echo "--- black/freeze/loudness (black_start or freeze_start lines = problem)"
ffmpeg -hide_banner -i $OUT -vf "blackdetect=d=0.1:pix_th=0.05,freezedetect=n=0.002:d=0.7" -af ebur128=peak=true -f null - 2>&1 | grep -E "black_start|freeze_start|^ +I:|Peak:" | tail -6
rm -rf fin; mkdir fin; ffmpeg -y -v error -i $OUT -vf "select='not(mod(n,36))'" -vsync 0 fin/%03d.jpg; montage fin/*.jpg -tile 9x3 -geometry 210x373+2+2 final.jpg
ffmpeg -y -v error -i $OUT -ac 1 -ar 16000 fin.wav; echo "--- what a listener hears in the final file:"; python3 -c "
import soundfile as sf,json
from asrlib import hear
a,sr=sf.read('fin.wav'); tl=json.load(open('tl.json')); it=tl['items']; cut=[0]+[it[len(it)*k//3]['s']-.05 for k in (1,2)]+[tl['dur']]
[print(hear(a[int(cut[k]*sr):int(cut[k+1]*sr)],sr)) for k in range(3)]" 2>&1 | grep -v arn
