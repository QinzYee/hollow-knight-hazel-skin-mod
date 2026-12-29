# 灰泽满 1.0 技能特效试画建议

2026-12-29 · 对照 Test 48 · 白波、黑波飞行段已进入 Test 49

先做白波与黑波的飞行段。两种波都让人认出绿冻，同时让玩家只看轮廓就知道是哪一级。动作、判定、伤害、速度、镜头、音效和剧情保护沿用现状。保留已经确认的上吼与下砸方向。

## 四个美术案例与一种替换方法

| 公开依据 | 实际观察 | 灰泽满可借鉴的部分 |
|---|---|---|
| Lightbringer 的 [光枪图集](https://github.com/TheodoreChristianRadu/Lightbringer/blob/a8e0fbbdc9235a58761f8950dcfb46c7d749e47e/Lightbringer/Resources/Lances.png)、[法术图集](https://github.com/TheodoreChristianRadu/Lightbringer/blob/a8e0fbbdc9235a58761f8950dcfb46c7d749e47e/Lightbringer/Resources/VoidSpells.png) 和 [贴图绑定](https://github.com/TheodoreChristianRadu/Lightbringer/blob/a8e0fbbdc9235a58761f8950dcfb46c7d749e47e/Lightbringer/Sprites.cs#L76-L98) | 光枪本体有硬边、细长的尖端和镂空状装饰，四周的速度笔触更软。代码分开处理光枪、角色、粒子、法术和物品栏。 | 先用剪影定弹头和尾形。只有前缘一小块硬高光，尾部用缺口和断笔表现速度。图案能省则省。 |
| Hollow Point 的 [开火闪光](https://github.com/TTacco/Hollow-Point/blob/4498cc599c0770194993f811e592ec29ead06590/HollowPoint/SpriteHandler.cs#L427-L444) 和 [弹体选择](https://github.com/TTacco/Hollow-Point/blob/4498cc599c0770194993f811e592ec29ead06590/HollowPoint/BulletBehaviour.cs#L96-L116) | 两张枪口闪光交替，按发射方向旋转，约 0.04 秒销毁。弹体单独换图。 | 人物手前的闪光只承担出手提示。连发时可改变最外侧一笔，主体、尖端和速度保持一致。它的 40 毫秒不直接套到本项目。 |
| Pale Court 的 [BoonSpells](https://github.com/PaleCourt/PaleCourt/blob/e3e96b3a620c0bb2fd705e094a10496dcc28ce2c/Charms/BoonSpells.cs#L97-L183) | 横向匕首呈扇形，下砸从中心向左右对称布置地刺，上方爆发按顺序生成，伤害体和余像分开结束。这些效果也会改变玩法。 | 借其方向和先后关系。横向只拖向后方，上吼先有整体轮廓再从上缘破开，贴地效果沿地面走。不会加入额外伤害、随机爆点或延长硬直。 |
| Sein 的 [横斩序列](https://github.com/dplochcoder/HollowKnight.Sein/blob/94e363215d21972d0a42cdad8ea03ab2442bea01/Sein/CKCSprites/Knight/007.SlashEffect/007-02-051.png)、[收尾帧](https://github.com/dplochcoder/HollowKnight.Sein/blob/94e363215d21972d0a42cdad8ea03ab2442bea01/Sein/CKCSprites/Knight/007.SlashEffect/007-04-046.png) 与 [二段跳波纹](https://github.com/dplochcoder/HollowKnight.Sein/blob/94e363215d21972d0a42cdad8ea03ab2442bea01/Sein/Effects/DoubleJumpWave.cs#L12-L17) | 横斩盛时是一片厚弧，退时只留细笔。二段跳的独立波纹在 0.225 秒内沿一个方向展宽并淡出。 | 先画饱满主形，再画“少掉一块”的收尾。只给薄雾或波纹做程序缩放。人物、头发和有脸的绿冻仍逐帧处理。 |
| Custom Knight 的 [Swapper 文档](https://github.com/PrashantMohta/HollowKnight.CustomKnight/blob/46cf73415dd29baa2fed98a9939f58f0c488bf12/docs/authors/swapper.md) | 区分按场景和对象的替换与全局替换。 | 按出现位置、对象、精灵集合和当前帧辨认特效。主角、演出替身和独立命中特效分开验收。 |

## 白波与黑波的第一轮画稿

先画白波 00、02、03 和黑波 00、02、04、05。把这七张放在同一局部坐标系里看，不要把每个裁切框单独居中。确认外形后补满两段共十个帧位，再和出手、命中接起来。见 [飞行帧表](fireball-study.csv)。

| 环节 | 白波 | 黑波 |
|---|---|---|
| 出手 | 手前短促亮一下，边缘留一条手绘的月牙缺口，不盖住脸。 | 先出现一条冷亮的裂口，暗色主体从中冲出。亮点面积小于白波。 |
| 弹头 | 圆润、略前倾，短耳往后压。冷灰绿果冻、竖眼，头顶保留奶油与单颗短梗红樱桃。 | 前缘更紧，轮廓中间有一道向后咬入的缺口。两道窄亮眼，不加 W 嘴。保留灰奶油与单颗短梗深红樱桃。暗部与洞窟背景之间留一截浅色边。 |
| 尾部 | 一条宽尾先拉开，再收成一粗一细两笔，最末一滴延迟脱开。 | 两条不等长的暗色尾带，中间露出背景，短尾先断，长尾向内卷。只在断口出现少量黑绿碎点。 |
| 穿过敌人 | 击中点留一小圈破开的薄膜，主弹继续飞行。 | 短促内收的亮痕，避免被误认成第二发弹体。 |
| 撞墙或消散 | 撞墙时向墙面压平，沿上下弹开。自然消散只收尾，不出现撞击。 | 碰墙后从接触点裂开，尾带跟进收掉。自然消散沿中心空隙断开。 |

白波、黑波每帧都保留奶油和单颗樱桃。缩小后优先简化奶油褶皱，保留樱桃与向后微弯的短梗，梗长约为樱桃直径的一半。首轮另补白波 01，见[八帧同轴对照](../../result_show/1.0/bolt-study-49/short-stem.html)。Test 49 用黑波 02、04 的弹头和尾带补齐 01、03，调整尾带弧度和长度。飞行段按原版弹头前缘和厚度对齐，奶油与樱桃另留上方空间，尾部长度独立调整。独立显示层保留头饰空间。见[成品图集与原版对照](../../result_show/1.0/bolt-study-49/test49.html)。出手、命中与消散沿用原版。

## 本项目怎么接

- [Test 48 构建](../../src/build48.ps1) 已含上吼、下砸，未编译旧版 [FireballVfx.cs](../../src/FireballVfx.cs)。这个文件可查对象名与复用逻辑，不能直接作为现版开关。尤其要另查 Ball End、Wisp、黑波螺旋和命中闪光实际显示的对象。
- [旧打包脚本](../../src/pack_fireball.py) 会对照整张原图的 Alpha 字节。新试画另开打包入口，保持原有坐标、朝向、锚点和槽位边界，允许轮廓内部挖空或补笔。需要超出原槽时先做独立的纯视觉子层，避免裁切。不覆盖旧版脚本或共享材质。
- [本地原始帧清单](../../art/original-vfx/manifest.json) 中，白波弹体为 4 帧、黑波 6 帧，均为 20 fps。白波图宽从 103 到 265 像素，局部右缘只从 1.89 移至 1.97。黑波 6 帧的局部右缘在 2.42 至 2.52 之间。弹头相对稳定，变形集中在尾部。坐标是画框边界，不能当作伤害距离。
- 出手闪光分别为 8、10 帧，均为 24 fps。黑波末四格为 1×1，先保留空拍。白波消散 3 帧、24 fps，撞墙 7 帧、30 fps。命中和黑波螺旋的 15 fps 是素材预览速度，不代表游戏事件间隔。各段可能重叠，不能把帧数相加当作前摇。
- 横斩留作第二轮。普通第一刀原始 6 个帧位只有 4 张不同精灵，编号 44、45、51、51、46、46。先改主弧与退弧，保留重复帧时长；另查 M、F、第二刀、上劈和下劈。下砸维持白砸偏绿、黑砸沿用已确认方案，不加落地小绿冻。

## 验收

1. 同轴对照原版、灰泽满与纯黑剪影。静止时看轮廓，原速连发时看方向和命中。放大只查穿帮。
2. 同时看明亮和暗色房间。白波不遮脸，黑波离开亮背景后仍看得清前缘。命中闪光和飞行弹体能同时分辨。
3. 近墙、贴墙反向、穿怪、连续施放、护符尺寸变化、对象池再次启用及切场景分别检查。核对原对象的判定与消失时间没有动。
4. 先交原版并排原速和带帧号慢放。试画通过后才进入测试包。外部项目只供研究，不打包其素材。


