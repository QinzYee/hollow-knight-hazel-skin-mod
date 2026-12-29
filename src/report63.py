from pathlib import Path
import json,csv,sys,collections,hashlib
D=Path('docs/v1.0/audit62');P=Path(sys.argv[1])/'BepInEx/plugins/HazelKnight';B=Path('dist/HazelKnight-1.0.0-test62/BepInEx/plugins/HazelKnight')
def read(p,sep=','):
 with open(p,encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter=sep))
def save(n,header,rows):
 with open(D/n,'w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(header.split('|'));w.writerows(rows)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files=[[f.name,sha(f),sha(P/f.name)] for f in sorted(B.iterdir()) if f.is_file()]
assert len(files)==21 and all(a==b for _,a,b in files)
save('files.csv','文件|Test62|实装',files)
scan=list(map(json.loads,(D/'scan.jsonl').read_text(encoding='utf8').splitlines()))
assert len(scan)==1004 and len([r for r in scan if r[0].startswith('level')])==501
libs={k:v for r in scan for k,v in r[3].items()}
actors=[(sc,i,n,lib,col,s) for fn,sc,items,*_ in scan for i,n,lib,col,s in items]
arrived={sc for sc,_,n,*_ in actors if n=='Knight Dream Arrival'}
assert arrived==set((P/'ArrivalScenes.txt').read_text(encoding='utf-8-sig').splitlines()) and len(arrived)==77
poses=collections.defaultdict(list)
for line in (P/'Hazel.tsv').read_text(encoding='utf-8-sig').splitlines():
 key=line.split('\t')[0];poses[key.split('|')[-1]].append(key)
scope={(r['library'],r['slot']):r['类别'] for r in read('docs/v1.0/scope.csv')}
runtime={(r['library'],r['slot'],r['frame']):r for r in read(D/'runtime.tsv','\t')}
groups=collections.defaultdict(list);data=[];main=collections.Counter()
for f in read(D/'live.csv'):
 lib,n,j,s,k=[f[t] for t in ['library','clip','frame','sprite','slot']]
 r=runtime.get((lib,k,j),{});hit=r.get('result','');tag='';note='';cat=scope.get((lib,k),'独立演员')
 if lib=='20600':
  if cat=='特效与附属层':tag='特效另计'
  elif hit:tag='直接映射'
  elif n in ('DG Warp','DG Warp In'):tag='过渡光效'
  elif n in ('Dreamer Lift','Dreamer Land','Look At King'):
   tag='有同源画稿未接';note=' / '.join(poses[s]);assert note
  elif n=='Dash Down':tag='缺专用动作';note='下冲途中，待核触发条件。落地已接'
  else:tag='暗形沿用';note='变身交界可再复核'
  main[tag]+=1
 elif lib in ('48','19','55','15'):
  if hit not in ('','-1'):tag='独立映射'
  elif lib in ('55','15'):tag='暗形沿用'
  elif n=='DN Item':tag='道具'
  else:tag='过渡光效'
  if n.startswith('DN ') and n!='DN Item':
   note='RestingGrounds_07 命中，Dream_Nailcollection 未接。后者有 DN Get 1–3 引用，DN End 未证实';assert r['alternate']=='-1'
 elif lib=='22':
  tag='剧情待接' if int(k)<5 or int(k)>=21 else '其他角色或环境'
  if tag=='剧情待接':note='Abyss_15 / Dream_Abyss。需独立演员和解除场景拦截'
 elif lib=='49':tag='蛛网待接' if s!='webbed_knight_break0006' else '破网闪光复核'
 elif lib=='119':tag='特殊坐姿待接' if n.startswith('Knight Sit') else '其他角色或环境'
 elif lib=='84':tag='其他角色或环境'
 elif lib=='264':tag='终战镜头单审' if n in ('Knight Pull','Knight Hang','Knight Split Antic','Knight Split') else '终战暗形候选'
 else:raise ValueError(lib)
 groups[(lib,k,n,cat)].append(tag)
 data.append([f['asset'],lib,k,n,j,s,tag,hit,note])
save('frames.csv','资源文件|库|槽位|动作|帧序从零起|原始帧|处理|实装规则返回|复用或限制',data)
save('clips.csv','库|槽位|动作|分组|播放帧位|分类明细',[[*k,len(v),' / '.join(f'{x} {y}' for x,y in collections.Counter(v).items())] for k,v in groups.items()])
targets=[]
for sc,i,n,lib,col,s in actors:
 tag=''
 if n=='Knight Dream Arrival':tag='已登记，检查场景加载时序'
 elif n=='Knight Cutscene Animator' and lib.endswith('#20600'):tag='法术演员已接'
 elif n=='Knight Lift':tag='独立演员未接，复用 Collect Magical 3'
 elif n=='Knight Idle' or n.startswith('Mimic Spider Fake'):tag='拟态单审，不自动改敌人'
 elif n=='Knight Sit':tag='专用坐姿未接'
 elif n in ['Knight Anim','Webbed Knight']:tag='蛛网未接'
 elif n in ['Knight Ball','Knight Split']:tag='终战逐镜判断'
 elif n=='Knight Dummy' and sc=='Dream_Nailcollection':tag='同库画稿已做，此场景被过滤'
 elif lib.endswith('339.assets#22') and n in ['Knight Dummy','Dummy','Dummy Over']:tag='剧情未接，场景被过滤'
 elif n in ['Knight Dummy','Knight Cutscene','Cutscene Knight'] and sc in ['Abyss_10','Abyss_12','Abyss_21','RestingGrounds_07']:tag='已接可见人物，详见逐帧表'
 elif n in ('Knight','Hero Death','Corpse Head','Knight Acid Death','Knight Spike Death'):tag='本体或死亡，已有规则'
 if tag:targets.append([sc,i,n,lib,col,s,tag])
save('actors.csv','场景或预制体文件|对象ID|对象名|动画库|初始集合|初始帧ID|判定',targets)
video=[]
for fn,sc,items,ls,cs,vs,art in scan:
 for id,n,num,file in vs:
  state='抽样未见需改的小比例本体，保留待复核'
  if n=='Intro':state='候选。脚步、面部、骨钉、背影和跳落作为连续段评估，先不单改背影'
  if n=='StagTunnelRun':state='已有 97 条乘客定位，元数据 116 帧，不以未定位帧认定漏画'
  if n.startswith('Final'):state='按约定保留结局，不计欠账'
  if n in ['Nailsmith','NailsmithPaint']:state='特写或画中画，暂留原版'
  video.append([file,id,n,num,state])
save('videos.csv','影片文件|ID|镜头|元数据帧数|判断',video)
save('libraries.csv','库|非空片段数|片段名',[[k,sum(c[1]>0 for c in v),' / '.join(c[0] for c in v if c[1])] for k,v in libs.items()])
save('candidates.csv','来源|对象ID|类型|资源名称',[[r[0],*v] for r in scan for v in r[6]])
print(main,collections.Counter(r[6] for r in data))
print('main clips',collections.Counter('full' if all(t=='直接映射' for t in v) else 'partial' if '直接映射' in v else 'none' for k,v in groups.items() if k[0]=='20600' and k[3]!='特效与附属层'))
print('all',len(data),len(libs),len(targets),len(video))
