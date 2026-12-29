"""Read original poses by library slot from the local game data, offline."""
import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
import numpy as np

def read_clips(game,slots):
    env=UnityPy.load(str(game/'resources.assets'))
    gen=TypeTreeGenerator('6000.0.61f1')
    gen.load_local_dll_folder(str(game/'Managed'))
    env.typetree_generator=gen
    objs=next(a for a in env.assets if a.name=='resources.assets').objects
    lib=objs[20600].read_typetree()['clips']
    if isinstance(slots,dict):
        slots=[i for i,c in enumerate(lib) if c['name'] in slots]
    atlases={}
    def sample(f):
        cid=f['spriteCollection']['m_PathID']
        assert cid in (20598,24416,21844)
        if cid not in atlases:
            collection=objs[cid].read_typetree()
            tid={20598:376,24416:413,21844:434}[cid]
            atlases[cid]=collection,tid,objs[tid].read().image.convert('RGBA')
        collection,tid,atlas=atlases[cid]
        d=collection['spriteDefinitions'][f['spriteId']]
        assert collection['textures'][d['materialId']]['m_PathID']==tid
        xy=np.array([[p['x'],p['y']] for p in d['positions']])*64
        uv=np.array([[p['x'],1-p['y']] for p in d['uvs']])
        uv=np.rint(uv*atlas.size).astype(int)
        x,y=np.rint(xy.min(0)).astype(int); X,Y=np.rint(xy.max(0)).astype(int)
        yy,xx=np.mgrid[Y-1:y-1:-1,x:X]
        lut=np.linalg.lstsq(np.c_[xy,np.ones(len(xy))],uv,rcond=None)[0]
        u,v=np.floor(np.stack((xx+.5,yy+.5,np.ones_like(xx)),axis=-1)@lut).astype(int).transpose(2,0,1)
        return np.array(atlas.crop((*uv.min(0),*uv.max(0))))[v-uv[:,1].min(),u-uv[:,0].min()],x,-Y,d['name']
    return {lib[k]['name']:lib[k] for k in slots}, {(lib[k]['name'],i):sample(f) for k in slots for i,f in enumerate(lib[k]['frames'])}
