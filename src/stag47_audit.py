from pathlib import Path
import imageio_ffmpeg as ff,subprocess,numpy as np,sys,csv
from scipy import ndimage as nd
g=Path(sys.argv[1]);out=Path('result_show/1.0/acquire-47')
out.mkdir(exist_ok=True,parents=True)
cmd=[ff.get_ffmpeg_exe(),'-loglevel','error','-i',str(g/'sharedassets8.resource'),'-vf','crop=400:240:680:260','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-']
d=subprocess.check_output(cmd)
frames=np.frombuffer(d,dtype='uint8').reshape(-1,240,400,3)
print(len(frames))
trace=[]
for i,a in enumerate(frames):
 lab,n=nd.label(a[:,:,0]>185)
 cells=[(x.start+680,y.start+260,x.stop-x.start,y.stop-y.start) for y,x in nd.find_objects(lab) if x.stop-x.start>=22 and 25<y.stop-y.start<100]
 cand=[(x+w/2,y+h/2) for x,y,w,h in cells if 38<=w<=50 and 60<=h<=73 and 770<=x<=905]
 trace.append([i,round(i/30,4),*(cand[0] if len(cand)==1 else ('',''))])
print('tracked',sum(r[2]!='' for r in trace),'unresolved',[r[0] for r in trace if r[2]==''])
with (out/'stag-anchors.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['decoded_frame','time_s','candidate_head_x','candidate_head_y']);w.writerows(trace)
