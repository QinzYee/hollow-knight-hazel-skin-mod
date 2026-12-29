from pathlib import Path
import zipfile
stage=Path('dist/HazelKnight-1.0.0-test48')
base=stage.with_name(stage.name[:-2]+'47')
target=stage/'BepInEx/plugins/HazelKnight'
info=(base/'README.txt').read_text(encoding='utf-8-sig').splitlines()[:4]
info[0]=info[0].replace('Test 47','Test 48')
info[2]='将 BepInEx 合并到游戏根目录。完整保留 16 个插件文件，包括新版 DLL、Acquisition.png、Acquisition.tsv 、WingStrips.tsv、Rider.png 和 Rider.tsv。'
(stage/'README.txt').write_text('\n'.join(info+['鹿角虫乘客按视频帧显示，原始视频和声音未更改。调整帝王之翼眼神与梦之钉手持细节。仅离线验证。']),encoding='utf-8-sig')
archive=stage.parent/(stage.name+'-HK-1.5.12620-win64.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for f in [stage/'README.txt',*sorted(target.iterdir())]:z.write(f,f.relative_to(stage))
with zipfile.ZipFile(archive) as z:
 assert len(z.namelist())==17 and z.testzip() is None
 for name in z.namelist():
    assert z.read(name)==(stage/name).read_bytes()
    if Path(name).name not in ('Acquisition.png','Acquisition.tsv','WingStrips.tsv') and (base/name).exists() and name.endswith(('.png','.tsv','.txt')) and name!='README.txt':assert z.read(name)==(base/name).read_bytes()
print(archive)


