using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using BepInEx;
using UnityEngine;
using UnityEngine.Rendering;
using UnitySceneManager = UnityEngine.SceneManagement.SceneManager;

namespace HazelKnight
{
    [BepInPlugin("hazel.knight.skin", "Hazel Knight", "0.5.58")]
    [BepInProcess("hollow_knight.exe")]
    [DefaultExecutionOrder(10000)]
    public sealed class HazelPlugin : BaseUnityPlugin
    {
        private readonly Dictionary<string, Pose> poses = new Dictionary<string, Pose>();
        private readonly MaterialPropertyBlock properties = new MaterialPropertyBlock();
        private readonly Vector3[] vertices = new Vector3[4];
        private readonly Vector2[] uv = new Vector2[4];
        private readonly Color32[] colors = new Color32[4];
        private readonly AttackRecovery recovery = new AttackRecovery();
        private float unnCrawlPhase = -1f;
        private readonly WingsVfx wingsVfx = new WingsVfx();
        private Texture2D atlas;
        private FireballVfx fireballVfx;
        private SuperDashVfx superDashVfx;
        private ScreamVfx screamVfx;
        private QuakeVfx quakeVfx;
        private AcquisitionSkin acquisition;
        private UnnFocusBubble unnBubble;
        private HeroController hero;
        private tk2dSprite originalSprite;
        private tk2dSpriteAnimator animator;
        private MeshRenderer originalRenderer;
        private MeshRenderer replacement;
        private Mesh mesh;
        private Material material;
        private Material originalMaterial;
        private bool hidingOriginal;
        private bool mirroredPose;
        private bool? wallOnLeft;
        private bool reported;
        private bool loggedMotion;
        private string lastClip;
        private string lastPose;
        private int lastFrame = -1;
        private float idleClock;
        private float dashExitTime;
        private float screamAirTime;
        private Color lastColor;

        private void Awake()
        {
            try
            {
                var directory = Path.GetDirectoryName(Info.Location);
                atlas = new Texture2D(2, 2, TextureFormat.RGBA32, false);
                atlas.name = "Hazel pose atlas";
                if (!ImageConversion.LoadImage(atlas, File.ReadAllBytes(Path.Combine(directory, "Hazel.png")), true))
                    throw new InvalidDataException("Could not load Hazel.png.");
                atlas.wrapMode = TextureWrapMode.Clamp;
                atlas.filterMode = FilterMode.Bilinear;
                foreach (var line in File.ReadAllLines(Path.Combine(directory, "Hazel.tsv")))
                {
                    var values = line.Split('\t');
                    if (values.Length != 7) throw new InvalidDataException("Invalid Hazel pose row.");
                    var pose = new Pose(values);
                    if (pose.X < 0 || pose.Y < 0 || pose.Width < 1 || pose.Height < 1 ||
                        pose.X + pose.Width > atlas.width || pose.Y + pose.Height > atlas.height)
                        throw new InvalidDataException("Hazel pose outside the atlas: " + values[0]);
                    poses.Add(values[0], pose);
                }
                foreach (var name in PoseSelection.RequiredPoses)
                    if (!poses.ContainsKey(name)) throw new InvalidDataException("Missing Hazel pose: " + name);
                Logger.LogInfo("Loaded " + poses.Count + " Hazel poses; waiting for a save to enter gameplay.");
            }
            catch (Exception error)
            {
                Logger.LogError(error);
                enabled = false;
            }
        }

        private void OnEnable()
        {
            var directory = Path.GetDirectoryName(Info.Location);
            try
            {
                fireballVfx = new FireballVfx(directory);
            }
            catch (Exception error)
            {
                Logger.LogWarning("Could not load Hazel fireball visuals: " + error);
            }
            try
            {
                superDashVfx = new SuperDashVfx(directory);
            }
            catch (Exception error)
            {
                Logger.LogWarning("Could not load Green Jelly Super Dash visuals: " + error);
            }
            try
            {
                screamVfx = new ScreamVfx(directory);
            }
            catch (Exception error)
            {
                Logger.LogWarning("Could not load Hazel scream spell visuals: " + error);
            }
            try
            {
                quakeVfx = new QuakeVfx(directory);
            }
            catch (Exception error)
            {
                Logger.LogWarning("Could not load Green Jelly dive visuals: " + error);
            }
            try
            {
                acquisition = new AcquisitionSkin(directory);
            }
            catch (Exception error)
            {
                Logger.LogWarning("Could not load Hazel scene stand-ins: " + error);
            }
            try
            {
                unnBubble = new UnnFocusBubble(directory);
            }
            catch (Exception error)
            {
                Logger.LogWarning("Could not load Hazel Unn focus bubble: " + error);
            }
        }

        private void LateUpdate()
        {
            try
            {
                UpdateSkin();
            }
            catch (Exception error)
            {
                ReleaseHero();
                Logger.LogError(error);
                enabled = false;
                return;
            }
            if (superDashVfx == null) return;
            try
            {
                superDashVfx.Update(hero, originalRenderer, animator);
            }
            catch (Exception error)
            {
                Logger.LogWarning("Could not update Green Jelly Super Dash visuals: " + error);
                superDashVfx.Dispose();
                superDashVfx = null;
            }
        }

        private void UpdateSkin()
        {
            var currentHero = HeroController.UnsafeInstance;
            if (currentHero != hero || (currentHero == null && replacement != null))
            {
                ReleaseHero();
                if (currentHero != null) Attach(currentHero);
            }
            if (replacement == null) return;

            var clip = animator.CurrentClip;
            var definition = originalSprite.CurrentSprite;
            var collection = originalSprite.Collection;
            var sourceMaterial = originalRenderer.sharedMaterial;
            if (clip == null || definition == null || collection == null || !originalRenderer.enabled ||
                !originalRenderer.gameObject.activeInHierarchy || sourceMaterial == null ||
                !PoseSelection.SupportsCollection(collection.spriteCollectionName, clip.name))
            {
                idleClock = 0;
                dashExitTime = 0;
                screamAirTime = 0;
                wallOnLeft = null;
                recovery.Reset();
                SetVisible(false);
                return;
            }

            var frame = Mathf.Clamp(animator.CurrentFrame, 0, Math.Max(0, clip.frames.Length - 1));
            bool breathing = clip.name == "Idle" || clip.name == "Lantern Idle";
            idleClock = breathing && clip.name == lastClip
                ? (idleClock + Time.deltaTime) % PoseSelection.BreathPeriod : 0;
            var motion = SelectMotion(clip, frame, definition.name, breathing);
            bool mirror = WallPoseNeedsMirror(clip.name);
            if (superDashVfx != null && SuperDashVfx.IsDeathFrame(definition.name) &&
                (clip.name.IndexOf("Death", StringComparison.Ordinal) >= 0))
                motion = default(Motion); // The original renderer now shows the replacement death art.
            if (motion.Name == null || (originalRenderer.forceRenderingOff && !hidingOriginal))
            {
                SetVisible(false);
                return;
            }

            if (originalMaterial != sourceMaterial)
            {
                if (material != null) Destroy(material);
                originalMaterial = sourceMaterial;
                material = new Material(sourceMaterial) { name = "Hazel player material", mainTexture = atlas };
                replacement.sharedMaterial = material;
            }
            if (clip.name != lastClip || (!breathing && frame != lastFrame) || motion.Name != lastPose ||
                mirror != mirroredPose)
            {
                Pose pose;
                if (!poses.TryGetValue(motion.Name, out pose))
                {
                    SetVisible(false);
                    return;
                }
                SetGeometry(pose, motion, definition, mirror);
                lastClip = clip.name;
                lastPose = motion.Name;
                lastFrame = frame;
                mirroredPose = mirror;
            }
            replacement.sortingLayerID = originalRenderer.sortingLayerID;
            replacement.sortingOrder = originalRenderer.sortingOrder;
            replacement.gameObject.layer = originalRenderer.gameObject.layer;
            originalRenderer.GetPropertyBlock(properties);
            properties.SetTexture("_MainTex", atlas);
            replacement.SetPropertyBlock(properties);

            Color color = originalSprite.color;
            color.a *= motion.Opacity;
            if (color != lastColor)
            {
                lastColor = color;
                for (int i = 0; i < colors.Length; i++) colors[i] = color;
                mesh.colors32 = colors;
            }
            SetVisible(true);
            if (unnBubble != null) unnBubble.Update(originalRenderer, clip.name, frame, color.a);
            if (!reported)
            {
                Logger.LogInfo("Hazel skin active in " + UnitySceneManager.GetActiveScene().name + " (" + clip.name + ").");
                reported = true;
            }
            if (!loggedMotion && clip.name == "Run")
            {
                Logger.LogInfo("Hazel run cycle entered.");
                loggedMotion = true;
            }
        }

        private void Attach(HeroController currentHero)
        {
            hero = currentHero;
            originalSprite = hero.GetComponent<tk2dSprite>();
            animator = hero.GetComponent<tk2dSpriteAnimator>();
            if (originalSprite == null || animator == null) return;
            originalRenderer = originalSprite.GetComponent<MeshRenderer>();
            if (originalRenderer == null) return;
            var costume = new GameObject("Hazel visual");
            costume.transform.SetParent(originalRenderer.transform, false);
            mesh = new Mesh { name = "Hazel pose quad" };
            mesh.MarkDynamic();
            lastColor = Color.white;
            for (int i = 0; i < colors.Length; i++) colors[i] = Color.white;
            mesh.vertices = vertices;
            mesh.colors32 = colors;
            mesh.triangles = new[] { 0, 3, 1, 2, 3, 0 };
            costume.AddComponent<MeshFilter>().sharedMesh = mesh;
            replacement = costume.AddComponent<MeshRenderer>();
            replacement.shadowCastingMode = ShadowCastingMode.Off;
            replacement.receiveShadows = false;
            replacement.enabled = false;
            try
            {
                wingsVfx.Attach(hero.dJumpWingsPrefab);
            }
            catch (Exception error)
            {
                Logger.LogWarning("Could not recolor Monarch Wings: " + error);
            }
            reported = false;
            loggedMotion = false;
        }

        private Motion SelectMotion(tk2dSpriteAnimationClip clip, int frame, string sprite, bool breathing)
        {
            string name = clip.name;
            float dt = Time.deltaTime;
            unnCrawlPhase = PoseSelection.AdvanceUnnCrawl(name, frame, unnCrawlPhase, dt);
            if (name == "Scream End")
                screamAirTime = .045f;
            else if ((name == "Airborne" || name == "Fall") && !hero.cState.onGround && screamAirTime > 0)
            {
                screamAirTime -= dt;
                recovery.Reset();
                return PoseSelection.ScreamAir();
            }
            else
                screamAirTime = 0;

            if (name == "Scream Start" && PlayerData.instance.screamLevel == 1)
            {
                recovery.Reset();
                return PoseSelection.ScreamAntic(frame);
            }

            if (name == "Quake Antic" && PlayerData.instance != null && PlayerData.instance.quakeLevel > 1)
            {
                recovery.Reset();
                return PoseSelection.QuakeCharge(frame, true);
            }

            bool walk = name == "Walk";
            bool gaitClip = walk || name == "Run" || name == "Sprint";
            bool walking;
            if (name == "Dash To Idle")
            {
                dashExitTime = 0;
                recovery.Reset();
                return PoseSelection.DashExit(frame, !hero.cState.onGround, IsMovingOnGround(out walking));
            }
            // Some transitions skip Dash To Idle. Only bridge into locomotion,
            // never hold the dash drawing over combat or a new jump.
            if (lastClip == "Dash") dashExitTime = .075f;
            if (dashExitTime > 0 && (gaitClip || name == "Fall"))
            {
                int beat = dashExitTime > .04f ? 0 : 1;
                dashExitTime -= dt;
                recovery.Reset();
                return PoseSelection.DashExit(beat, !hero.cState.onGround, gaitClip);
            }
            dashExitTime = 0;
            if (gaitClip && (recovery.Continues(walk) ||
                (PoseSelection.IsGroundStrike(lastClip) && IsMovingOnGround(out walking))))
                return recovery.Resume(walk, clip.fps, dt);
            if (PoseSelection.IsAttackTail(name, frame) && IsMovingOnGround(out walking))
                return recovery.Resume(walking, walking ? 10 : 12, dt);

            recovery.Reset();
            return breathing ? PoseSelection.Breathe(idleClock, name == "Lantern Idle")
                : PoseSelection.Select(name, frame, clip.frames.Length, sprite, unnCrawlPhase, !hero.cState.onGround);
        }

        private bool IsMovingOnGround(out bool walking)
        {
            float conveyor = hero.cState.onConveyor ? hero.conveyorSpeed : 0;
            float speed = Mathf.Abs(hero.current_velocity.x - conveyor);
            walking = hero.cState.inWalkZone || speed <= hero.WALK_SPEED * 1.05f;
            return hero.cState.onGround && !hero.cState.recoiling &&
                speed > 0.32f && Mathf.Abs(hero.move_input) > 0.08f;
        }

        private bool WallPoseNeedsMirror(string clip)
        {
            bool slide = clip == "Wall Slide";
            bool charging = clip == "SD Wall Charge";
            bool impact = clip == "SD Hit Wall";
            if (!slide && !charging && !impact && clip != "SD Dash")
            {
                wallOnLeft = null;
                return false;
            }

            bool spriteFacesRight = originalRenderer.transform.TransformVector(Vector3.left).x > 0;
            // Capture travel before the impact animation in case the collision
            // flags have not caught up when the first impact frame is drawn.
            if (clip == "SD Dash")
            {
                if (lastClip != clip || !wallOnLeft.HasValue) wallOnLeft = !spriteFacesRight;
                return false;
            }
            if (slide)
            {
                if (hero.wallSlidingL == hero.wallSlidingR) return true;
                wallOnLeft = hero.wallSlidingL;
            }
            else if (hero.touchingWallL != hero.touchingWallR)
                wallOnLeft = hero.touchingWallL;
            else if (hero.wallSlidingL != hero.wallSlidingR)
                wallOnLeft = hero.wallSlidingL;

            // Without a recorded wall, the charge starts facing out and the
            // collision starts facing along its incoming dash.
            return wallOnLeft.HasValue ? spriteFacesRight != wallOnLeft.Value : impact;
        }

        private void SetGeometry(Pose pose, Motion motion, tk2dSpriteDefinition definition, bool mirror)
        {
            var floor = motion.Floor ?? Mathf.Clamp(definition.boundsData[0].y - definition.boundsData[1].y * 0.5f,
                -1.47f, -0.68f);
            float scale = motion.Scale / 132f;
            float x = motion.X - pose.AnchorX * scale;
            float y = floor + motion.Y - (pose.Height - pose.AnchorY) * scale;
            float right = x + pose.Width * scale;
            float upper = y + pose.Height * scale;
            vertices[0] = new Vector3(x, y, 0);
            vertices[1] = new Vector3(right, y, 0);
            vertices[2] = new Vector3(x, upper, 0);
            vertices[3] = new Vector3(right, upper, 0);
            float leftUv = (float)pose.X / atlas.width;
            float rightUv = (float)(pose.X + pose.Width) / atlas.width;
            if (mirror)
            {
                float swap = leftUv;
                leftUv = rightUv;
                rightUv = swap;
            }
            float bottomUv = 1 - (float)(pose.Y + pose.Height) / atlas.height;
            float topUv = 1 - (float)pose.Y / atlas.height;
            uv[0] = new Vector2(leftUv, bottomUv);
            uv[1] = new Vector2(rightUv, bottomUv);
            uv[2] = new Vector2(leftUv, topUv);
            uv[3] = new Vector2(rightUv, topUv);
            mesh.vertices = vertices;
            mesh.uv = uv;
            mesh.RecalculateBounds();
        }

        private void SetVisible(bool visible)
        {
            if (!visible)
            {
                unnCrawlPhase = -1f;
                if (unnBubble != null) unnBubble.Reset();
            }
            replacement.enabled = visible;
            if (visible == hidingOriginal) return;
            originalRenderer.forceRenderingOff = visible;
            hidingOriginal = visible;
        }

        private void ReleaseHero()
        {
            wingsVfx.Detach();
            if (unnBubble != null) unnBubble.Detach();
            unnCrawlPhase = -1f;
            if (hidingOriginal && originalRenderer != null) originalRenderer.forceRenderingOff = false;
            hidingOriginal = false;
            if (replacement != null) Destroy(replacement.gameObject);
            if (mesh != null) Destroy(mesh);
            if (material != null) Destroy(material);
            hero = null;
            originalRenderer = null;
            originalMaterial = null;
            originalSprite = null;
            animator = null;
            replacement = null;
            mesh = null;
            material = null;
            lastClip = null;
            dashExitTime = 0;
            lastPose = null;
            lastFrame = -1;
            mirroredPose = false;
            wallOnLeft = null;
            idleClock = 0;
            screamAirTime = 0;
            recovery.Reset();
        }

        private void OnDisable()
        {
            ReleaseHero();
            if (unnBubble != null)
            {
                unnBubble.Dispose();
                unnBubble = null;
            }
            wingsVfx.Dispose();
            if (fireballVfx != null)
            {
                fireballVfx.Dispose();
                fireballVfx = null;
            }
            if (superDashVfx != null)
            {
                superDashVfx.Dispose();
                superDashVfx = null;
            }
            if (screamVfx != null)
            {
                screamVfx.Dispose();
                screamVfx = null;
            }
            if (quakeVfx != null)
            {
                quakeVfx.Dispose();
                quakeVfx = null;
            }
            if (acquisition != null)
            {
                acquisition.Dispose();
                acquisition = null;
            }
        }

        private void OnDestroy()
        {
            if (atlas != null) Destroy(atlas);
        }

        private struct Pose
        {
            public readonly int X, Y, Width, Height, AnchorX, AnchorY;

            public Pose(string[] fields)
            {
                X = Parse(fields[1]); Y = Parse(fields[2]); Width = Parse(fields[3]);
                Height = Parse(fields[4]); AnchorX = Parse(fields[5]); AnchorY = Parse(fields[6]);
            }

            private static int Parse(string field) { return int.Parse(field, CultureInfo.InvariantCulture); }
        }
    }
}
