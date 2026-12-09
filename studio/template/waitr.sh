# keeps the render alive for ~9 min, restarting it if it died; prints progress. Run repeatedly until done.
cd /home/claude/work
NF=$(python3 -c "import json;print(round(json.load(open('tl.json'))['dur']*30))")
for i in $(seq 55); do
  n=$(ls frames 2>/dev/null | grep -c '^[0-9]'); [ $n -ge $NF ] && break
  pgrep -f "ep.py video" >/dev/null || (SPP=5 nohup setsid python3 ep.py video 0 99999 >> render.log 2>&1 &)
  sleep 10
done
echo "frames: $(ls frames | grep -c '^[0-9]') of $NF; $(grep FRAME render.log | tail -1)"
