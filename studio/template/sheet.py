import sys,glob; from PIL import Image,ImageDraw
o,c,*fs=sys.argv[1:]; c=int(c); fs=sorted(sum([glob.glob(f) for f in fs],[])); ims=[Image.open(f).convert('RGB') for f in fs]; w,h=ims[0].size; r=-(-len(ims)//c); s=Image.new('RGB',(c*w,r*h))
for i,(m,f) in enumerate(zip(ims,fs)): s.paste(m,((i%c)*w,(i//c)*h)); ImageDraw.Draw(s).text(((i%c)*w+6,(i//c)*h+4),f.split('/')[-1][:-4],fill='yellow',stroke_width=2,stroke_fill='black')
s.save(o,quality=90)
