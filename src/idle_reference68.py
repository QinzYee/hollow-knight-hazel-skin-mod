from pathlib import Path
import sys
from PIL import Image
g=Path(sys.argv[1]);out=Path('result_show/1.0/birth-68');out.mkdir(exist_ok=True,parents=True)
import base64,json
from native_v1 import read_clips
a0,x0,y0,n=read_clips(g,[0])[1]['Idle',0]
ref=json.loads(Path('result_show/1.0/audit62/story.js').read_text()[14:-1])[0]
assert n==ref[1] and a0.tobytes()==base64.b64decode(ref[-1])
print(n,x0,y0)
pic=Image.fromarray(a0)
pic.save(out/(n+'.png'))
pic.resize((pic.width*8,pic.height*8),0).save(out/(n+'-8x.png'))
