from pathlib import Path
import csv
from collections import defaultdict, Counter
root = Path(__file__).resolve().parents[1]
data = root/'docs/v1.0'
preview = root/'result_show/1.0'
preview.mkdir(parents=True, exist_ok=True)
assets = {20600:'resources.assets',48:'sharedassets242.assets',55:'sharedassets337.assets',
          15:'sharedassets338.assets',22:'sharedassets339.assets',19:'sharedassets345.assets'}
def save(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f).writerows(rows)

groups = {
 '移动与朝向': [0,1,2,4,10,11,12,13,35,47,48,55,60,61,64,66,78,79,80,83,97,104,132,134,199,203,204,211],
 '骨钉与梦之钉':[3,5,8,9,21,26,102,107,108,109,124,146,147,149,162],
 '受击与复活':[16,18,19,20,23,24,37,44,45,46,52,54,56,65,135,136,163,213],
 '聚集与法术':[49,50,51,53,69,70,91,92,93,100,110,111,112,113,114,115,116],
 '冲刺能力':[84,85,87,90,95,96,120,122,170,171],
 '水面':[128,129,130,209,210],
 '乌恩形态':[151,155,156,*range(172,185),*range(186,193),194,195,196],
 '梦之门':[125,131,205,206,207,208],
 '互动与出入场':[22,36,38,39,41,42,43,57,58,59,75,76,77,82,94,101,137,139,185,193,200,201,202],
 '拾取与能力获取':[*range(27,33),62,63,67,68,73,138,140,141,142,143,148,168,169,197,198],
 '特效与附属层':[6,7,14,15,17,25,33,72,81,86,88,89,99,103,105,117,118,119,121,123,126,127,133,144,150,152,153,154,*range(157,162),166,167],
 '特殊演出':[164,165,212]}
by_slot={i:g for g,slots in groups.items() for i in slots}
assert len(by_slot)==sum(map(len,groups.values()))
def classify(lib,i):
    if lib==22: return '出生地回忆','完整保护'
    if lib==48 and i==0: return '入梦抵达','替换人物'
    if lib==48 and i==1: return '梦之钉道具','核对图层'
    if lib!=20600: return '独立获取演出','分段复核'
    g=by_slot[i]
    if g=='特殊演出': return g,'分段复核'
    if g=='特效与附属层': return g,'核对图层'
    return g,'替换人物'

frames=defaultdict(list)
with (data/'frames.csv').open(encoding='utf-8-sig') as f:
    for row in csv.DictReader(f):
        frames[int(row['library']),int(row['slot'])].append(row)
with (data/'clips.csv').open(encoding='utf-8-sig') as f:
    header,*rows=csv.reader(f)
assert header[0]=='asset'
fixed=[header]
work=[header+['类别','默认处理','首批对照']]
seen=set()
first=[0,4,48,47,61,2,9,60,10]
for row in rows:
    if len(row)==len(header)-1:
        row=[assets[int(row[0])]]+row
    assert len(row)==len(header)
    lib,i=map(int,row[1:3])
    assert row[0]==assets[lib] and (lib,i) not in seen
    seen.add((lib,i))
    fixed.append(row)
    seq=frames.get((lib,i),[])
    assert len(seq)==int(row[7]) and all(x['clip']==row[3] and int(x['frame'])==j for j,x in enumerate(seq))
    assert len({(x['collectionID'],x['spriteID']) for x in seq})==int(row[8])
    if seq:
        pilot=(lib==20600 and i in first) or (lib==48 and i==0)
        work.append(row+[*classify(lib,i),'是' if pilot else ''])
assert set(frames)<=seen and len(work)-1==len(frames)==248
save(data/'clips.csv',fixed)
save(data/'scope.csv',work)
print(Counter(x[-2] for x in work[1:]))
print(Counter(x[-3] for x in work[1:]))
guide=[['clip','frame','sprite','ms_at_nominal_fps','left','bottom','right','top','width','height','repeat']]
for lib,i in [(20600,i) for i in first]+[(48,0)]:
    clip=next(r for r in work[1:] if r[1:3]==[str(lib),str(i)])
    prev=None
    for j,x in enumerate(frames[lib,i]):
        tx,ty=map(float,x['texelXY'].split(','))
        xs,ys=zip(*(map(float,p.split(',')) for p in x['boundsXY'].split()))
        l,b,r,t=round(min(xs)/tx),round(min(ys)/ty),round(max(xs)/tx),round(max(ys)/ty)
        guide.append([x['clip'],j,x['sprite'],round(1000*j/float(clip[4]),2),l,b,r,t,r-l,t-b,int(prev==x['spriteID'])])
        prev=x['spriteID']
save(data/'pilot.csv',guide)
print(len(guide)-1,len(set(x[2] for x in guide[1:])))

# Draw only measured local bounds. No texture or game process is needed.
from html import escape
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1480" height="1220" viewBox="0 0 1480 1220">',
     '<rect width="1480" height="1220" fill="#172331"/>',
     '<g font-family="Microsoft YaHei, sans-serif" fill="#ecf4fa">']
def label(x,y,s,size=15,color='#ecf4fa'):
    svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}">{escape(str(s))}</text>')
label(35,49,'灰泽满  1.0     /     首批动作的原版帧位',28)
label(35,86,'每格一个帧位，按序号排列。框为局部精灵边界，十字为枢轴。各行独立缩放，框内包含武器或光效。',16)
label(35,116,'薄荷色为新图，灰色为延续上一张，金色竖线标记循环起点。时间按资源标称帧率计算。',15,'#a7b9ca')
for n,name in enumerate(dict.fromkeys(x[0] for x in guide[1:])):
    seq=[x for x in guide[1:] if x[0]==name]
    row=next(r for r in work[1:] if r[3]==name and r[-1])
    y=142+105*n
    svg.append(f'<rect x="23" y="{y}" width="1434" height="98" rx="7" fill="#213446"/>')
    label(40,y+34,name,19)
    label(40,y+66,f'{float(row[4]):g} fps    {len(seq)} 帧 / {row[8]} 图',14,'#a7b9ca')
    w=min(106,1220/len(seq))
    scale=min((w-7)/(2*max(max(abs(x[4]),abs(x[6])) for x in seq)),62/(max(x[7] for x in seq)-min(x[5] for x in seq)))
    py=y+8+max(x[7] for x in seq)*scale
    for j,(_,_,_,_,l,b,r,t,ww,hh,repeat) in enumerate(seq):
        px=225+(j+.5)*w
        color='#8497a9' if repeat else '#70dec3'
        if row[5]=='1' and int(row[6])==j or row[5]=='0' and j==0:
            svg.append(f'<path d="M{px-w/2} {y+6}v85" stroke="#ffc879" stroke-width="3"/>')
        svg.append(f'<rect x="{px+l*scale}" y="{py-t*scale}" width="{ww*scale}" height="{hh*scale}" stroke="{color}" fill="{color}" fill-opacity=".14"/>')
        svg.append(f'<path d="M{px-3} {py}h6 M{px} {py-3}v6" stroke="white"/>')
        label(px-7,y+88,f'{j:02}',12,color)
svg.append('</g></svg>')
(preview/'timing.svg').write_text('\n'.join(svg),encoding='utf-8')
