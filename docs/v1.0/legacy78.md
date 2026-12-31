# Hazel Knight Test 88 · Windows Steam 1.5.78.11833

安装包为 `dist/HazelKnight-1.0.0-test88-HK-1.5.78.11833-win64.zip`，仅含插件和说明。需已有 BepInEx 5 x64。退出游戏后，把已有 HazelKnight 插件目录移到 plugins 外备份，再将压缩包里的 BepInEx 目录合并到旧版游戏根目录。保留 27 个插件文件。不要将两个版本的 DLL 或 Hazel.tsv 混用。未验证 Lumafly、Modding API 或其他换皮插件共存。

## 复现构建

使用 Steam Windows depot 367521 的清单 4539921744901848404。构建会校验原版 Assembly-CSharp.dll 的 SHA-256。沿用 Test 87 素材和现有 Test 88 构建依赖，在项目根目录用 PowerShell 7 运行以下命令。路径按本机 Steam 库填写。BepInExCore 仅用于引用 BepInEx 5 与 Harmony。

```powershell
$legacy = 'F:/Game/steam/steamapps/content/app_367520/depot_367521/hollow_knight_Data'
$current = 'F:/Game/steam/steamapps/common/Hollow Knight'
./src/build73.ps1 -Version 88 -Legacy78 -GameData $legacy -BepInExCore "$current/BepInEx/core"
uv run --no-project --with UnityPy --with typetreegeneratorapi python src/check_legacy78.py "$current/hollow_knight_Data" $legacy
```

## 离线验证

- Unity 2020.2.2f1 的 TK2D 类型来自 Assembly-CSharp。翅膀贴图按 graphicsFormat 判断 sRGB。已确认 HeroController.UnsafeInstance 与 tk2dSprite.UpdateMaterial 存在。
- 两版共比对 8 个动画库，包含主角、梦境到达、深渊演出、帝王之翼、诺斯克及辐光。旧版主角库为 19580，214 个片段、1487 个帧位。乌恩之形的 Slug Turn B、BS 和对应 Quick 动作共 8 个键按旧版精灵名改写。另有 8 个帧位仅原生几何边界变化，替换图沿用独立锚点。
- 使用旧版实际帧重新执行 CheckAll45，1167 个替换键全部命中，未预期的回退为 0。记录在 `result_show/1.0/scream-88-HK-1.5.78.11833/`。
- 未启动游戏。加载器启动、运行时挂钩、各场景触发和最终显示效果仍需实机确认。
