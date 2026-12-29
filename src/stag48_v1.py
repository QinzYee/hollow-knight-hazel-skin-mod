from pathlib import Path
import imageio_ffmpeg as ff,subprocess,numpy as np,sys,csv
from scipy import ndimage as nd
g=Path(sys.argv[1]);out=Path('result_show/1.0/stag-48')
out.mkdir(exist_ok=True,parents=True)
from PIL import Image,ImageDraw,ImageFont
cmd=[ff.get_ffmpeg_exe(),'-loglevel','error','-i',str(g/'sharedassets8.resource'),'-vf','crop=400:240:680:260','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-']
d=subprocess.check_output(cmd)
frames=np.frombuffer(d,dtype='uint8').reshape(-1,240,400,3)
import motion_v1 as rig,nail_v1 as nail
from cool_v1 import cool
from outline_v1 import outline
from inner_ink_v1 import internal
from PIL import ImageFilter
rig.school_knit=rig.anchored_uniform=rig.global_fit=rig.dress36=rig.dress37=True
def rider(lean,lag):
    im=Image.new('RGBA',rig.SIZE)
    coat=Image.new('RGBA',rig.SIZE)
    nail.draw_coat(coat,'side',7,0,(2,-9,23,41,0),(-9,23),turn_deg=35)
    im.alpha_composite(coat)
    nail.draw_head(im,(1,-1,-2+lean,.75,[(-3,7,5.2,7.4),(-20,6,2.7,6.6)],'side'),lag,.88,-8)
    p=internal(outline(cool(rig.resolve(im))))
    return p.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
# Camera-space x/y is tied to the mask centre, not the moving lamps.
track={}
for i,a in enumerate(frames):
 lab,n=nd.label(a[:,:,0]>185)
 for y,x in nd.find_objects(lab):
    if 38<=x.stop-x.start<=50 and 60<=y.stop-y.start<=73 and 770<=680+x.start<=905:
        track[i]=(round(680+(x.start+x.stop)/2),round(260+(y.start+y.stop)/2)+12)
track.update({9:(836,412),10:(836,411),11:(839,410),34:(888,402),35:(893,402),81:(864,403),98:(833,402)})
# Visible face edges emerging from behind the foreground pillars.
skip={41,42,43,96,97}
assert set(track)==set(range(9,111))-skip
poses={}
atlas=Image.new('RGBA',(12*112,10*112))
trace=[]
results={}
for i,(x,y) in sorted(track.items()):
    prev=track.get(i-3,(x,y))[1];dy=y-prev
    phase=(int(np.clip(round(dy/3),-3,3)),int(np.clip(round((y-404)/4),-2,3)))
    if phase not in poses:poses[phase]=rider(phase[1]*.6,-14+phase[0]*2)
    spr=poses[phase].crop((20,-6,124,98))
    # Face centre at (52,60); chair rail passes over the lower jacket.
    left=x-52;top=y-60
    Y,X=np.mgrid[:104,:104];u=X-52;v=Y-60
    video=frames[i,top-260:top-260+104,left-680:left-680+104].astype(float)
    assert video.shape==(104,104,3)
    rgba=np.array(spr).astype(float)
    rgb=rgba[:,:,:3]
    alpha=rgba[:,:,3]/255
    rail=np.interp(u,[-52,-27,-20,-12,-5,4,9,12,20,30,52],[31,31,30,28,25,24,26,31,35,35,35])
    alpha*=np.clip(rail-v+1,0,1)
    # Warm pools from the three suspended lamps; leave their cores in front.
    lamps=[(10,867,406,60),(35,863,408,65),(81,866,377,61)]
    light=np.zeros_like(u,dtype=float)
    for at,lx,ly,spd in lamps:
        dist=np.hypot(u+x-(lx+(at-i)*spd),v+y-ly)
        light=np.maximum(light,.71*np.exp(-(dist/76)**2)+.28*np.exp(-(dist/30)**2))
        alpha*=np.clip((dist-19)/6,0,1)
        if at==10:lampDist=dist.copy()
        else:lampDist=np.minimum(lampDist,dist)
    # Extra foreground bloom in the middle of the tunnel.
    light=np.maximum(light,{33:.19,34:.43,35:.30,36:.20,37:.17,38:.12}.get(i,0))
    rgb[:]=rgb*[.96,.965,1.0]+[2,2,4]
    rgb[:]=rgb*(1-light[:,:,None])+np.array([255,242,255])*light[:,:,None]
    # Close the old inner horn contours with a feathered tint sampled from
    # the open sky between them, never a rectangular patch of the video.
    fill=np.median(video[23:33,50:54],axis=(0,1))
    sky=np.clip((16-abs(u))/2,0,1)*np.clip((v+58)/3,0,1)*np.clip((-v-14)/3,0,1)
    sky*=(1-alpha)
    sky*=np.clip((v+58)/2,0,1)
    if i==81:sky*=0
    if i in (10,11,34,35):sky*=np.clip((lampDist-20)/5,0,1)
    rgb[:]=(rgb*alpha[:,:,None]+sky[:,:,None]*fill)/np.maximum(1e-6,(alpha+sky)[:,:,None])
    alpha+=sky
    if i in (9,40,44,95,98,99,110):
        # Keep low-luminance foreground occluders in front of the rider.
        edge=nd.gaussian_filter(video[:,:,2],1.2)
        if i==9:alpha*=np.clip((u+20)/17,0,1);rgb*=.70
        if i==98:alpha*=np.clip((u-9)/12,0,1)
        if i==44:alpha*=np.clip((u+47)/10,0,1)
        if i==40:alpha*=np.clip((25-u)/11,0,1)
        if i in (9,40,44,98):alpha*=np.clip((edge-8)/22,0,1)
    q=Image.fromarray(np.clip(np.dstack((rgb,alpha*255)),0,255).astype('uint8')).convert('RGBa').filter(ImageFilter.GaussianBlur(.64)).convert('RGBA')
    ax=i%12*112+4;ay=i//12*112+4
    atlas.paste(q,(ax,ay))
    trace.append([i,left,top,ax,ay])
    p=Image.fromarray(frames[i]).convert('RGBA')
    p.alpha_composite(q,(left-680,top-260))
    results[i]=p
atlas.save(out/'Rider.png')
with (out/'Rider.tsv').open('w',newline='') as f:csv.writer(f,delimiter='\t').writerows(trace)
def show(idx,name):
    img=Image.new('RGB',(4*224,((len(idx)+3)//4)*236))
    for k,i in enumerate(idx):
        x,y=track[i];a=results[i].crop((x-680-60,y-260-58,x-680+52,y-260+60)).resize((224,236),0)
        ImageDraw.Draw(a).text((2,2),str(i));img.paste(a,(k%4*224,k//4*236))
    img.save(out/(name+'.png'))
show([9,10,11,12,16,25,34,35,40,44,50,81,82,95,98,104],'review')

# Verify the shipped coordinates against the isolated passenger layer.
from pathlib import Path
from shutil import copy2
target=Path('dist/HazelKnight-1.0.0-test48/BepInEx/plugins/HazelKnight')
for n in ['Rider.png','Rider.tsv']:copy2(out/n,target/n)
page=Image.open(target/'Rider.png')
assert page.size==(1344,1120)
seen=set()
for row in csv.reader((target/'Rider.tsv').read_text().splitlines(),delimiter='\t'):
    i,x,y,ax,ay=map(int,row);assert i not in seen
    seen.add(i)
    tile=page.crop((ax,ay,ax+104,ay+104))
    assert tile.getbbox() is not None
    check=Image.fromarray(frames[i]).convert('RGBA')
    check.alpha_composite(tile,(x-680,y-260))
    assert np.array_equal(np.asarray(check),np.asarray(results[i]))
assert seen==set(track) and len(seen)==97 and len(frames)==115
print('Stag: 97 visible rider positions, 18 hidden frames, verified round trip.')
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',20)
sheet=Image.new('RGB',(1120,640),'#121c32')
d=ImageDraw.Draw(sheet)
for col,name in enumerate(['原版','灰泽满  Test 48']):
    d.text((280+560*col,24),name,anchor='mm',font=font,fill='white')
    for row,i in enumerate([16,35]):
        im=Image.fromarray(frames[i]) if col==0 else results[i]
        im=im.crop((30,46,310,192)).resize((560,292),Image.Resampling.LANCZOS)
        sheet.paste(im,(col*560,48+row*296))
sheet.save(out/'comparison.png')

# Enlarged, equal-scale hand and face checks against the source cels and Test 47.

