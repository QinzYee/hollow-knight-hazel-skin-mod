"""Build clean-install Test 88 archives from pinned upstream files and plugin ZIPs."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".workbuddy/integrated88"
OUT = ROOT / "dist_integrated"
PLUGIN = "BepInEx/plugins/HazelKnight/"
RELEASE = "https://github.com/BepInEx/BepInEx/releases/download/v5.4.23.6/"
FILES = {
    "BepInEx_win_x64_5.4.23.6.zip": (RELEASE + "BepInEx_win_x64_5.4.23.6.zip",
        "6c57a714a892efb4e9e1fef63d608a3391f30ec984031c465404e4ee381a0755"),
    "LICENSE": ("https://raw.githubusercontent.com/BepInEx/BepInEx/v5.4.23.6/LICENSE",
        "e6e534ef6f4347b6449407ee046a3d09cb0174c6f688c996ad0bed94b74b3933"),
}


def fetch(name):
    url, digest = FILES[name]
    path = CACHE / name
    if not path.exists():
        with urlopen(url, timeout=90) as response:
            data = response.read()
    else:
        data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected SHA-256 for {name}")
    if not path.exists():
        path.write_bytes(data)
    return path


def build(version, loader):
    name = f"HazelKnight-1.0.0-test88-HK-{version}-win64"
    with ZipFile(ROOT / "dist" / (name + ".zip")) as source:
        if f"Hollow Knight {version} Win64" not in source.read("README.txt").decode("utf-8-sig"):
            raise ValueError("Plugin package version mismatch")
        plugins = {k: source.read(k) for k in source.namelist() if k.startswith(PLUGIN) and not k.endswith("/")}
    if len(plugins) != 27 or PLUGIN + "HazelKnight.dll" not in plugins:
        raise ValueError("Unexpected Test 88 payload")
    files = {**loader, **plugins}
    files["HazelKnight-README.txt"] = f"""灰泽满 Test 88 整合版  |  空洞骑士 {version}  |  Windows x64

适用于未安装其他模组的 Steam 游戏。已含 BepInEx 5.4.23.6，不含游戏本体。
请核对游戏版本，两个版本的整合包只能选一个。

1. 退出游戏。在 Steam 库右键《空洞骑士》，选择“管理”→“浏览本地文件”。
2. 将压缩包内的全部内容解压到 hollow_knight.exe 所在目录，不要多套一层文件夹。
3. 确认 winhttp.dll 和 hollow_knight.exe 并排，直接从 Steam 启动游戏。

如果提示替换已有文件，请先取消并检查是否装过其他加载器。
未生效时，检查 BepInEx/logs 或 BepInEx/LogOutput.log 是否记录了 Hazel Knight。
卸载时退出游戏，移走本包添加的文件。请保留游戏本体和存档。
若后来安装了其他插件，请仅移走 BepInEx/plugins/HazelKnight，保留共用加载器。

本包经过离线校验，未做游戏内实测。
BepInEx  https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.6
""".replace("\n", "\r\n").encode("utf-8-sig")
    dest = OUT / (name + "-Integrated.zip")
    with TemporaryDirectory(dir=OUT) as tmp:
        archive = Path(tmp) / dest.name
        with ZipFile(archive, "w", ZIP_DEFLATED) as z:
            for k, data in files.items():
                if ".." in k or "\\" in k or ":" in k or k.startswith("/"):
                    raise ValueError(k)
                z.writestr(k, data)
        with ZipFile(archive) as z:
            if len(z.namelist()) != len(files) or any(z.read(k) != v for k,v in files.items()):
                raise ValueError("Package validation failed")
        archive.replace(dest)
    print(dest.name, len(files), "files")


if __name__ == "__main__":
    CACHE.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(exist_ok=True)
    with ZipFile(fetch("BepInEx_win_x64_5.4.23.6.zip")) as z:
        # Keep the game's own changelog.txt intact.
        loader = {("BepInEx/CHANGELOG.txt" if k == "changelog.txt" else k): z.read(k)
                  for k in z.namelist()}
    loader["BepInEx/LICENSE.txt"] = fetch("LICENSE").read_bytes()
    for version in ("1.5.78.11833", "1.5.12620"):
        build(version, loader)
