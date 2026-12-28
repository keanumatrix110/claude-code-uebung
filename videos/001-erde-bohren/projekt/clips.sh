# Einzelbilder -> Clips: leichtes Leuchten, Hochskalieren, Schärfe, feines Korn
cd /tmp/claude-0/s/965082987487/scratchpad/film
python3 - <<'P' > ranges.txt
exec(open('shots.py').read().split('def S()')[0].split("exec(open(DIR+'/lib.py').read())")[1])
for k,(a,b) in RNG.items(): print(k,a,b-a)
P
while read n a c; do
 [ -n "$1" ] && ! echo ",$1," | grep -q ",$n," && continue
 ffmpeg -nostdin -v error -y -framerate 24 -start_number $a -i frames/%05d.png -frames:v $c -filter_complex "[0]format=gbrp,split[a][b];[b]curves=all='0/0 0.62/0 1/0.75',gblur=sigma=11[g];[a][g]blend=all_mode=screen:all_opacity=0.38,scale=1080:1920:flags=lanczos,unsharp=5:5:0.55,vignette=PI/6.5,noise=alls=4:allf=t,format=yuv420p" -c:v libx264 -crf 15 -preset fast -g 12 hf/assets/$n.mp4
done < ranges.txt
