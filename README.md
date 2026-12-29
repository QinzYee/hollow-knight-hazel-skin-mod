# Hazel Knight · 1.0 Test 63

灰泽满角色模组，适配 Windows Steam《空洞骑士》1.5.12620 和 BepInEx 5。当前主角已映射 1154/1159 个目标帧位，含独立演出共 1236/1368。离线匹配不能证明每个场景已触发。

| 任务 | 入口 |
| --- | --- |
| 从零制作另一位角色 | [制作 SOP、验收表与故障排查](docs/character-sop.md) |
| 继续 Hazel | [计划及剩余动作](PLAN-1.0.md) · [原始帧表](docs/v1.0/frames.csv) · [Test 62 历史审计](docs/v1.0/audit62/README.md) |
| 找旧版本、重建当前版 | [归档与恢复](docs/recovery.md) · [旧版说明](docs/legacy-0.5.md) |
| 修改人物与特效 | [主角渲染](src/PreviewV1.cs) · [帧匹配](src/FrameRule.cs) · [刀光](src/silver61.js) · [特效调研](docs/v1.0/spell-art-study.md) |

## 本机构建

在项目根目录用 PowerShell 7 运行 `pwsh -NoProfile -File src/build63.ps1`。需要本地 Test 62 基包、特效清单、游戏 Managed 和 BepInEx/core。新克隆先按恢复文档补齐输入。构建会运行离线检查并生成 dist 下的 Test 63 ZIP，不安装、不启动游戏。

源码、规则、帧索引和文档由 Git 管理。art 放本机素材，result_show 放离线预览，dist 保留当前包和直接依赖。存档、视频、游戏文件和本机历史库不随源码发布。src 下带旧编号的脚本仍可能被新版引用，请从当前构建脚本反查依赖。
