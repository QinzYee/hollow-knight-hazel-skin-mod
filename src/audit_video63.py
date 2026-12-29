from pathlib import Path
import sys,subprocess,json,UnityPy,os
g=Path(sys.argv[1]);out=Path('result_show/1.0/audit62')
for r in map(json.loads,open('docs/v1.0/audit62/scan.jsonl',encoding='utf8')):
 if not r[5]:continue
 a=next(a for a in UnityPy.load(str(g/r[0])).assets if a.name==r[0])
 for id,n,num,file in r[5]:
  d=a.objects[id].read_typetree()['m_ExternalResources']
  with open(g/file,'rb') as f:
   f.seek(d['m_Offset']);data=f.read(d['m_Size'])
  import tempfile
  with tempfile.NamedTemporaryFile(delete=False,suffix='.mp4') as tmp:tmp.write(data)
  result=subprocess.run([sys.argv[2],'-loglevel','error','-y','-i',tmp.name,'-vf',f"select='eq(mod(n,{max(1,num//12)}),{num//24})',scale=152:86,tile=6x2",'-frames:v','1',str(out/(n+'.jpg'))],capture_output=True)
  Path(tmp.name).unlink()
  print(n,result.returncode,result.stderr[:100],flush=True)


