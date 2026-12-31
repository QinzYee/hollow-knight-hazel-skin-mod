"""Publish the two Test 88 compatibility builds with the approved Test 91 art."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZIP_DEFLATED
from build_integrated import ROOT, PLUGIN, fetch, CACHE

VERSION = '2.0.0'
OUT = ROOT / 'dist' / ('HazelKnight-' + VERSION + '-Release')
NOTE = '安装说明（使用前必看！）.txt'
TARGETS = ('1.5.12620', '1.5.78.11833')


def instructions(game, integrated):
    kind = '整合包' if integrated else '单包'
    steps = """本包已包含 BepInEx 5.4.23.6。适合尚未安装加载器的游戏。
如果游戏目录已有 BepInEx、winhttp.dll 或其他加载器，请先取消安装，避免覆盖。已有 BepInEx 5 x64 请下载同一游戏版本的 Plugin 单包。
把压缩包中的全部内容复制到游戏根目录，确保 winhttp.dll 与 hollow_knight.exe 在同一层。""" if integrated else r"""本包需要已安装 BepInEx 5 x64。没有加载器时，请下载同一游戏版本的 Integrated 整合包。
升级时先把原来的 BepInEx\plugins\HazelKnight 文件夹移到游戏目录外备份。只改名仍会被加载。
将压缩包内的 BepInEx 文件夹合并到游戏根目录，保留已有的其他插件。"""
    text = fr"""灰泽满 Hazel Knight {VERSION} · {kind}
适用游戏版本  Hollow Knight {game}  |  Steam Windows 64 位

请先在游戏标题画面核对版本。四个包只需选一个，不能混用。
本包只更换角色外观和特效，无需替换存档。其他换肤模组或加载器的兼容性未经验证。

安装步骤
1. 退出游戏。打开 Steam 库，右键《空洞骑士》，选择“管理”→“浏览本地文件”。
2. 找到 hollow_knight.exe 所在的游戏根目录。把下载的 ZIP 解压到临时文件夹。
3. {steps}
4. 确认下列路径存在，避免多套一层文件夹。
   BepInEx\plugins\HazelKnight\HazelKnight.dll
   BepInEx\plugins\HazelKnight\MintSlash.png
5. 从 Steam 启动游戏，进入存档查看角色。请保留 HazelKnight 文件夹内的全部 27 个文件。

未生效时
检查游戏版本、目录层级、重复安装及 BepInEx\LogOutput.log。
日志显示插件内部版本 1.0.0.88 属正常情况，本次更新沿用该版本的兼容代码。

卸载与还原
退出游戏，把 BepInEx\plugins\HazelKnight 移出游戏目录。若之前有备份，可将其放回原位置。
不要删除其他模组共用的加载器或游戏存档。

项目与反馈  https://github.com/QinzYee/hollow-knight-hazel-skin-mod
"""
    if integrated:
        text += 'BepInEx  https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.6\n许可文件  BepInEx/LICENSE.txt\n'
    return text.replace('\n', '\r\n').encode('utf-8-sig')


def main():
    CACHE.mkdir(exist_ok=True, parents=True)
    OUT.mkdir(exist_ok=True, parents=True)
    atlas = (ROOT / 'result_show/1.0/slash-91/MintSlash.png').read_bytes()
    assert atlas[16:24] == bytes.fromhex('00000fc000000800')
    with ZipFile(fetch('BepInEx_win_x64_5.4.23.6.zip')) as z:
        loader = {('BepInEx/CHANGELOG.txt' if k == 'changelog.txt' else k): z.read(k) for k in z.namelist()}
    loader['BepInEx/LICENSE.txt'] = fetch('LICENSE').read_bytes()
    payloads = []
    for game in TARGETS:
        with ZipFile(ROOT / f'dist/HazelKnight-1.0.0-test88-HK-{game}-win64.zip') as z:
            assert f'Hollow Knight {game} Win64' in z.read('README.txt').decode('utf-8-sig')
            files = {k: z.read(k) for k in z.namelist() if k.startswith(PLUGIN) and not k.endswith('/')}
        assert len(files) == 27 and files[PLUGIN+'HazelKnight.dll'][:2] == b'MZ'
        assert sha256(files[PLUGIN+'MintSlash.png']).hexdigest() == '66637b1be36b68e7731772ad958f47be84e682c7650b4131a8ad7c78111ba5fb'
        files[PLUGIN+'MintSlash.png'] = atlas
        payloads.append(files)
        for integrated in (False, True):
            kind = 'Integrated' if integrated else 'Plugin'
            dest = OUT / f'HazelKnight-{VERSION}-HK-{game}-win64-{kind}.zip'
            package = {**(loader if integrated else {}), **files, NOTE: instructions(game, integrated)}
            with ZipFile(dest, 'w', ZIP_DEFLATED) as z:
                for k, v in package.items():
                    assert not any(x in k.lower() for x in ('..','\\',':','readme','debugmod','recording','.dat','.log')) and not k.startswith('/')
                    z.writestr(k, v)
            with ZipFile(dest) as z:
                assert not z.testzip() and len(z.namelist()) == len(package)
                assert all(z.read(k) == v for k,v in package.items())
                assert ('winhttp.dll' in z.namelist()) == integrated
                print(dest.name, dest.stat().st_size, sha256(dest.read_bytes()).hexdigest())
    assert payloads[0].keys() == payloads[1].keys()
    print('Version-specific files:', [k for k in payloads[0] if payloads[0][k]!=payloads[1][k]])
    assert payloads[0][PLUGIN+'HazelKnight.dll'] != payloads[1][PLUGIN+'HazelKnight.dll']


if __name__ == '__main__':
    main()
