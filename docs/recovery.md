# 版本查找与恢复

本机历史库在项目同级的 **hollow_hazel_history/20261230-test63**。它与项目在同一块盘，只用于回退。换机前另存一份到独立介质。不要公开整个目录，里面有存档、排查快照、Git 配置及私人素材。

- 找能玩的版本先打开历史库的 versions.csv。用版本号筛选，优先选 ZIP，核对 SHA256。目录和 ZIP 可以是同一版，不能相加当作版本数。0.5.57 是上代服装参考，0.5.58 仅存档。现版用 Test 63。
- 取回某次预览或素材，按原相对路径从 result_show 或 art 复制。旧构建脚本可能依赖更早的 dist 目录，先在独立副本恢复对应输入。历史库的 src 是整理前快照，不保证每个旧包都有一一对应的源码提交。
- 查源代码用 git tag --list 和 git log --oneline。用 git worktree add --detach ../hazel-review v1.0.0-test63 可在隔离目录查阅该版。git-backup 是整理前的 .git 完整副本，含未引用对象，仅供故障恢复，不要用它覆盖现仓库。

## 从干净克隆重建 Test 63

在克隆根目录用 PowerShell 7 执行。将路径换成实际历史库和游戏目录。恢复脚本先检查全部输入的 SHA256，已有不同内容时停止。仅恢复构建所需的 23 个文件。若要继续绘画，还需历史库的 art 和对应的 result_show 参考素材。

~~~powershell
$history = 'F:/vibe_project/hollow_hazel_history/20261230-test63'
pwsh -NoProfile -File src/restore63.ps1 -Archive $history
pwsh -NoProfile -File src/build63.ps1 -GameData 'F:/Game/steam/steamapps/common/Hollow Knight/hollow_knight_Data'
~~~

需要 Windows .NET Framework 4 的 csc.exe、对应游戏和 BepInEx 5。构建从 Test 62 继承图集，用原始帧索引生成新增映射并编译 DLL。比较解压后的 TSV、PNG 和检查结果，ZIP 时间戳及编译生成的 DLL 标识可能变化。安装只在目标目录确实是完整 Test 62 时使用 install63.ps1。当前已装 63 无需重复安装。

## 下一版归档

保留现版、上一版和实际输入。打包后记录版本号、源提交、输入清单、安装包 SHA256 和未验证场景。先在空目录恢复并运行构建，再把失去引用的产物移出工作区。历史库存放私人文件，不随 Git 推送。禁止把存档或整份游戏目录当构建输入提交。
