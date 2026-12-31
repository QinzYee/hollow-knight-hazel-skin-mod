# 辐光终战与诺斯克拟态排查

## Test 82 后复核 · 辐光裂壳六帧

只要仍能辨认小骑士原有衣服，就继续替换。按原库顺序检查 Split Antic 02–03 和 Split 00–03，并将原图暗部提亮对照。283 仍有披风褶线，已换为校服。279 左侧有灰色柄状物，下方有腿部轮廓，未见可辨认的披风褶线或衣摆。274、281 为裂光和触手，277、269 仍见白色面具，躯干已被虚空遮住，276 只剩裂开的面具和黑影。后续 Ball 与 Form 均未见衣料。此次未改包。

[六帧局部](../../result_show/1.0/radiance-83/split-six.png) · [完整精灵和局部慢放](../../result_show/1.0/radiance-83/split-5x.gif) · [原图暗部提亮](../../result_show/1.0/radiance-83/shadows.png) · [虚空形态](../../result_show/1.0/radiance-83/void.png)

## Test 80 虫腿和衣服衔接

服装沿用 Test 76 实装待机图。按假身朝向逐帧确定领口到裙摆的方向，跑动 9–14 的角度保持在 121° 至 127°，以竖直向下为 0°。转身单独核对。原披风遮挡区按现有虫腿走向补接，除整图连通性外，沿标出的腿段逐段检查透明度。此项不能判断肢体结构和朝向是否自然，仍需看动画。

[局部修复](../../result_show/1.0/encounters-80/repair.png) · [跑动循环](../../result_show/1.0/encounters-80/run.gif) · [变身慢放](../../result_show/1.0/encounters-80/reveal.gif) · [腿段检查](../../result_show/1.0/encounters-80/leg-checks.tsv)

## Test 77–79 实施结果

- Test 77 沿途和战前假身复用 Test 76 的 40 个候选主角帧位，仍按场景、对象和当前集合过滤。
- Test 78 普通诺斯克三场共用 53 张图。19–24 处理完整伪装，扭头时用待机身体对齐领口，正脸发根在面具之后。其余 47 张只换假身服装，取自 Test 76 待机帧。原披风盖住的细颈与腿按相邻姿态推断，空处透明。只打包贴图差异，运行时在本地副本上应用。保留有翼诺斯克的大黄蜂拟态。
- Test 79 增加两场辐光的 10 张完整替身，覆盖 11 个引用帧位。279 起保留裂壳和虚空演出。
- [服装前后对照](../../result_show/1.0/encounters-79/compare-detail.png) · [完整虫体](../../result_show/1.0/encounters-79/after.png) · [扭头](../../result_show/1.0/encounters-79/Nosk.png) · [终战](../../result_show/1.0/encounters-79/Radiance.png)

本次验证覆盖本机图集坐标、规则、打包和离线合成。示意顺序不代表实际状态机播放时序。未启动游戏，未验证运行时材质、切场或首次复制图集的耗时。

## Test 76 初始排查记录（替换范围以本页上方为准）

2026-12-30 · Windows Steam 1.5.12620 · Test 76。按本机 Unity 资源还原画面，检查场景父子关系、初始显隐、动画器默认片段和 PlayMaker 动作、对象及片段字符串。下文帧序从 00 起。图中斜杠后是集合内精灵 ID，各格为适应画幅独立缩放，只用于辨识角色。

主角渲染绑定 HeroController。共用主角动画库的其他对象需要单独接入。两场辐光、普通神居诺斯克、变体和有翼场景都已列入 Test 76 的 ArrivalScenes.txt，通用入梦不重复计算。

## 辐光

[64 个候选帧位](../../result_show/1.0/radiance-nosk-audit/radiance.png) · [无上辐光的虚空之手](../../result_show/1.0/radiance-nosk-audit/hand.png)

两场共用 sharedassets407.assets 的动画库 264 和集合 267（Radiance Cln）。64 个候选播放帧位去重为 53 张。替换以 Death 下的 Knight Split 和实际显示的精灵为条件。

| 片段 | 处理 | 依据 |
| --- | --- | --- |
| Knight Pull 00、Knight Hang 00–07 | 换完整角色，保留原暗部、拖影和拉扯方向 | Pull 与 Hang 首帧同为 273。Hang 其余为 284、270、275、278、282、271、272 |
| Knight Split Antic 00–01 | 换，沿用前一段的阴影过渡 | 280、283 仍可见整张面具和躯干 |
| Knight Split Antic 02–03、Knight Split 00–03 | 保留，慢放核对交界 | 279 起已经切开面具，余下为裂光、残片和虚空 |
| Knight Ball、Form、Idle、两组 Slash 及其 Antic、Unform | 保留全部 47 个帧位 | 黑球、虚空形态和触手攻击 |

**普通辐光**（Dream_Final_Boss，level407）。对象 516 的初始状态为关闭，启用自动播放槽位 54 Hang。控制器 2645 有隐藏 Hero、取位置、激活 Knight Split、移动和播放 Split Antic 的记录。Pull 也是状态名，不能据此断言槽位 53 单独播放。覆盖上述 10 张图即可兼容两条引用。

**无上辐光**（GG_Radiance，level459）。对象 947 的默认槽位同为 54，但自动播放关闭。控制器 3752 在 Knight Break Antic 交接时指定 Knight Split Antic，优先检查 280 和 283。其余按实际精灵命中，避免强制补播 Hang。两场初始精灵 191 采样区域的 Alpha 全为 0，保留透明占位。两场的 Hollow Shade、背景暗影、辐光本体和无上辐光的 Shade Lord Hand 均保留。

## 诺斯克

[普通诺斯克变身和战斗](../../result_show/1.0/radiance-nosk-audit/nosk.png) · [有翼诺斯克的大黄蜂拟态](../../result_show/1.0/radiance-nosk-audit/hornet.png)

| 场景及对象 ID | 处理 | 离线依据 |
| --- | --- | --- |
| Deepnest_31，Fake1 375、Fake2 2517、Fake3 1138 | 换成灰泽满，沿用原触发、显隐和消失时机 | Mimic Spider Fake1–3 默认片段依次为 Idle、LookUp、Run。Fake3 控制器还引用 Airborne 和指定帧播放 |
| Deepnest_30，Mimic Spider Fake4 368 | 仅实际切到 Knight 后换 | 初始是 Hornet Cln 26，动画器启用且自动播主角库 20600 的 Idle。检查当前集合，保留真正的大黄蜂画面 |
| Deepnest_32 402、GG_Nosk 71、GG_Nosk_V 94 | 换 Mimic Spider 子对象 Knight Idle | 初始可见，自动播 Idle。父对象的渲染器起初关闭。跟随子对象显隐，避免变身后仍有替身 |
| 上述三场的 Mimic Spider 父对象 409、78、101 | 仅换伪装完整的精灵 19–24 | 独立库 sharedassets290.assets 94，集合 92。Hollow Idle 19 仅在显示时处理，Transform 1 全四帧 20–23，Transform 2 首帧 24。完整 Transform 也引用同批 ID |
| Transform 2 从 01 起及后续战斗、尸体 | 保留 | 25 首次露出细长连接和感染囊，面具已成为怪物器官。后续 ID 0 也被战斗待机使用 |
| GG_Nosk_Hornet 的 Nosk Transform 223 和 Hornet Nosk 517 | 整段保留 | 独立库 31 的 Intro Idle 和变身素材明确为大黄蜂 |

Test 76 的 Idle 9、LookUp 6、Run 13、Airborne 12 共 40 个候选主角帧位都有现成映射。40 是可复用范围，实际假身只需按当前精灵取图。敌人图集 19–24 需逐帧对位，尤其是扭头和运动模糊。另发现 sharedassets486.assets 中的同名预制体，单凭资源所在文件不扩展场景白名单。

## 执行与复核

先接沿途假身和战前待机，再处理扭头到露馅，最后做终战暗化。先查对象、集合和精灵，再决定替换。失配、关闭、切场或中断时仅撤下本模组画面。保持原状态机、敌人判定、材质和音效。逐帧检查 Fake3 掉落、Fake4 启动、子对象与父对象交接、24 → 25、283 → 279。

本轮未解析出完整 PlayMaker 状态树，状态名和动作字符串结合组件配置用于判断可能路径。未验证各难度、重战、跳过或实际渲染时序。这里列出的 10 张终战图和 6 张变身图是待处理的源精灵数，实际新画数量取决于复用情况，不计入已完成覆盖率。
