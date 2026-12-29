"""Apply rebuilt costume cels without moving any Test 34 atlas entries."""
import shutil,zipfile
from PIL import Image
from inner_ink_v1 import internal
from outline_v1 import outline

def publish(root,work,run,read,save,red,detail=False):
    src=root/'dist/HazelKnight-1.0.0-test34/BepInEx/plugins/HazelKnight'
    page,db=read(src)
    art,poses=read(work/'doors')
    slug=work/'slug'
    slug.mkdir(exist_ok=True)
    for name in ('Hazel.png','Hazel.tsv'):
        shutil.copy2(work/'core'/name,slug/name)
    run('unn',slug)
    recovery,grubs=read(slug)
    assert len(db)==920 and len(poses)==840 and poses.keys()<=db.keys()
    changes=[]
    for key,(x,y,w,h,u,v) in poses.items():
        assert db[key]==(x,y,w,h,u,v)
        box=(x,y,x+w,y+h)
        if key.startswith('Slug '):
            if not key.startswith('Slug Up|2|'):continue
            l,t,W,H,U,V=grubs[key]
            assert (w,h,u,v)==(W,H,U,V)
            tile=red(internal(outline(recovery.crop((l,t,l+W,t+H)))))
        else:tile=red(art.crop(box))
        if tile.tobytes()!=page.crop(box).tobytes():
            page.paste(tile,(x,y))
    if detail:
        target=work/'uniform'
        target.mkdir(exist_ok=True)
        clean=Image.new('RGBA',(4096,4008))
        for x,y,w,h,*_ in set(poses.values()):
            clean.paste(page.crop((x,y,x+w,y+h)),(x,y))
        save(target,clean,poses)
        return
    old,_=read(src)
    for key,(x,y,w,h,u,v) in db.items():
        box=(x,y,x+w,y+h)
        if page.crop(box).tobytes()!=old.crop(box).tobytes():
            assert key in poses and not key.startswith('Collect')
            changes.append(key)
    assert any(k.startswith('Slug Up|2|') for k in changes)
    stage=root/'dist/HazelKnight-1.0.0-test35'
    dest=stage/'BepInEx/plugins/HazelKnight'
    dest.mkdir(parents=True,exist_ok=True)
    for f in src.iterdir():
        if f.name!='Hazel.png':shutil.copy2(f,dest/f.name)
    page.save(dest/'Hazel.png')
    info=(src.parents[2]/'README.txt').read_text(encoding='utf-8-sig').splitlines()[:4]
    info[0]=info[0].replace('Test 34','Test 35')
    (stage/'README.txt').write_text('\n'.join(info+['统一裙腰与衣摆遮挡，修正乌恩恢复、入水和下砸收势。仅离线验证。']),encoding='utf-8-sig')
    archive=stage.parent/(stage.name+'-HK-1.5.12620-win64.zip')
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for f in [stage/'README.txt',*sorted(dest.iterdir())]:z.write(f,f.relative_to(stage))
    with zipfile.ZipFile(archive) as z:
        assert len(z.namelist())==9 and z.testzip() is None
        for name in z.namelist():assert z.read(name)==(stage/name).read_bytes()
    (work.parent/'changed.txt').write_text('\n'.join(changes),encoding='utf8')
    print('changed',len(changes),'of',len(db),archive)

