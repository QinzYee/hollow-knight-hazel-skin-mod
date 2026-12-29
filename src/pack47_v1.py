from pathlib import Path
import zipfile
stage=Path('dist/HazelKnight-1.0.0-test47')
base=stage.with_name(stage.name[:-2]+'46')
target=stage/'BepInEx/plugins/HazelKnight'
info=(base/'README.txt').read_text(encoding='utf-8-sig').splitlines()[:4]
info[0]=info[0].replace('Test 46','Test 47')
info[2]='将 BepInEx 合并到游戏根目录。完整保留 14 个插件文件，包括新版 DLL、Acquisition.png、Acquisition.tsv 和 WingStrips.tsv。'
(stage/'README.txt').write_text('\n'.join(info+['接入帝王之翼、梦之钉获取演出。翅膀在运行时取自原游戏。保留两帧白闪及独立道具。鹿角虫过场未修改。仅离线验证。']),encoding='utf-8-sig')
archive=stage.parent/(stage.name+'-HK-1.5.12620-win64.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for f in [stage/'README.txt',*sorted(target.iterdir())]:z.write(f,f.relative_to(stage))
with zipfile.ZipFile(archive) as z:
 assert len(z.namelist())==15 and z.testzip() is None
 for name in z.namelist():
    assert z.read(name)==(stage/name).read_bytes()
    if (base/name).exists() and name.endswith(('.png','.tsv','.txt')) and name!='README.txt':assert z.read(name)==(base/name).read_bytes()
print(archive)
