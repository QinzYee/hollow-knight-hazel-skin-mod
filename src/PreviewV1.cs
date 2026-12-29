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
#if STORY63
    [BepInPlugin("hazel.knight.skin", "Hazel Knight", "1.0.0.63")]
#elif ROAR62
    [BepInPlugin("hazel.knight.skin", "Hazel Knight", "1.0.0.62")]
#elif INK57
    [BepInPlugin("hazel.knight.skin", "Hazel Knight", "1.0.0.57")]
#elif EDGE54
    [BepInPlugin("hazel.knight.skin", "Hazel Knight", "1.0.0.54")]
#elif EDGE53
    [BepInPlugin("hazel.knight.skin", "Hazel Knight", "1.0.0.53")]
#elif BELL52
    [BepInPlugin("hazel.knight.skin", "Hazel Knight", "1.0.0.52")]
#elif SLASH50
    [BepInPlugin("hazel.knight.skin", "Hazel Knight", "1.0.0.50")]
#elif BOLT49
    [BepInPlugin("hazel.knight.skin", "Hazel Knight", "1.0.0.49")]
#elif STAG48
    [BepInPlugin("hazel.knight.skin", "Hazel Knight", "1.0.0.48")]
#elif ACQUIRE47
    [BepInPlugin("hazel.knight.skin", "Hazel Knight", "1.0.0.47")]
#elif MAGIC46
    [BepInPlugin("hazel.knight.skin", "Hazel Knight", "1.0.0.46")]
#elif DEATH45
    [BepInPlugin("hazel.knight.skin", "Hazel Knight", "1.0.0.45")]
#elif BENCH44
    [BepInPlugin("hazel.knight.skin", "Hazel Knight", "1.0.0.44")]
#elif SHRIEK43
    [BepInPlugin("hazel.knight.skin", "Hazel Knight", "1.0.0.43")]
#elif SHADE42
    [BepInPlugin("hazel.knight.skin", "Hazel Knight", "1.0.0.42")]
#else
    [BepInPlugin("hazel.knight.skin", "Hazel Knight", "1.0.0.39")]
#endif
    [BepInProcess("hollow_knight.exe")]
    [DefaultExecutionOrder(10000)]
    public sealed partial class HazelPlugin : BaseUnityPlugin
    {
        private readonly Dictionary<string, Pose> poses = new Dictionary<string, Pose>();
        private readonly FrameRule frameRule = new FrameRule();
        private readonly MaterialPropertyBlock properties = new MaterialPropertyBlock();
        private readonly Vector3[] vertices = new Vector3[4];
        private readonly Vector2[] uv = new Vector2[4];
        private readonly Color32[] colors = new Color32[4];
        private Texture2D atlas;
        private QuakeVfx quake;
        private ScreamVfx scream;
#if BOLT49
        private Bolt49 bolts;
#endif
        private DreamArrival arrival;
        private DreamArrival cloak;
        internal static bool PreserveScene(string scene)
        {
            return scene == "Dream_Abyss" || scene == "Abyss_15" || scene == "White_Palace_20";
        }
        private void OnEnable()
        {
            if (atlas == null || scream != null) return;
#if BOLT49
            try { bolts = new Bolt49(Path.GetDirectoryName(Info.Location)); }
            catch (Exception error) { Logger.LogError(error); }
#endif
#if DEATH45
            try { WatchDeaths(); }
            catch(Exception error) { StopDeaths(); Logger.LogError(error); }
#endif
#if SHADE42
            try { cloak = new DreamArrival(Path.GetDirectoryName(Info.Location),true); }
            catch (Exception error) { Logger.LogError(error); }
#endif
            try { arrival = new DreamArrival(Path.GetDirectoryName(Info.Location)); }
            catch (Exception error) { Logger.LogError(error); }
            try { quake = new QuakeVfx(Path.GetDirectoryName(Info.Location), PreserveScene); }
            catch (Exception error) { Logger.LogError(error); }
            try { scream = new ScreamVfx(Path.GetDirectoryName(Info.Location), PreserveScene); }
            catch (Exception error) { Logger.LogError(error); }
        }
        private HeroController hero;
        private tk2dSprite originalSprite;
        private tk2dSpriteAnimator animator;
        private MeshRenderer originalRenderer;
        private MeshRenderer replacement;
        private Mesh mesh;
        private Material material;
        private Material originalMaterial;
        private bool hidingOriginal;
        private string lastKey;
        private readonly HashSet<string> missingHeroFrames = new HashSet<string>();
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
                    frameRule.Register(values[0]);
                }
                Logger.LogInfo("Loaded " + poses.Count + " Hazel poses; waiting for a save to enter gameplay.");
            }
            catch (Exception error)
            {
                Logger.LogError(error);
                enabled = false;
            }
        }

        private void LateUpdate()
        {
#if BOLT49
            if (bolts != null)
            {
                try { bolts.Tick(PreserveScene(UnitySceneManager.GetActiveScene().name)); }
                catch (Exception error) { bolts.Dispose(); bolts=null; Logger.LogError(error); }
            }
#endif
#if STAG48
            TickRider();
#endif
#if ACQUIRE47
            try { UpdateAcquire(); }
            catch(Exception error) { ReleaseAcquire(); Logger.LogError(error); }
#endif
#if MAGIC46
            try { UpdateMagic(); }
            catch(Exception error) { ReleaseMagic(); Logger.LogError(error); }
#endif
#if DEATH45
            try { UpdateDeaths(); }
            catch(Exception error) { StopDeaths(); Logger.LogError(error); }
#endif
            try { if (cloak != null) cloak.Tick(); }
            catch (Exception error)
            {
                if (cloak != null) cloak.Dispose();
                cloak = null;
                Logger.LogError(error);
            }
            try { if (arrival != null) arrival.Tick(); }
            catch (Exception error)
            {
                if (arrival != null) arrival.Dispose();
                arrival = null;
                Logger.LogError(error);
            }
            try
            {
                UpdateSkin();
            }
            catch (Exception error)
            {
                ReleaseHero();
                Logger.LogError(error);
                enabled = false;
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
            if (scream != null) scream.UpdateNormal(originalRenderer);

            var clip = animator.CurrentClip;
            var definition = originalSprite.CurrentSprite;
            var collection = originalSprite.Collection;
            var sourceMaterial = originalRenderer.sharedMaterial;
            if (definition == null || collection == null || !originalRenderer.enabled ||
                !originalRenderer.gameObject.activeInHierarchy || sourceMaterial == null ||
                !FrameRule.Supports(collection.spriteCollectionName,clip==null ? null : clip.name) ||
                (originalRenderer.forceRenderingOff && !hidingOriginal))
            {
                SetVisible(false);
                return;
            }
            var scene = UnitySceneManager.GetActiveScene().name;
            bool valid = clip != null && clip.frames != null && clip.frames.Length > 0;
            var key = frameRule.Resolve(poses, collection.spriteCollectionName, valid ? clip.name : null,
                valid ? animator.CurrentFrame : -1, valid ? clip.frames.Length : 0,
                valid && clip.wrapMode == tk2dSpriteAnimationClip.WrapMode.Once, definition.name, false);
            Pose pose;
            if (key == null ||
                !poses.TryGetValue(key, out pose))
            {
                if (collection.spriteCollectionName == "Knight" &&
                    missingHeroFrames.Count < 80) {
                    string id = scene+" / "+(valid ? clip.name : "<held>")+" / "+definition.name;
                    if (missingHeroFrames.Add(id)) Logger.LogInfo("Unmapped hero frame: "+id);
                }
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
            if (key != lastKey) { SetGeometry(pose); lastKey = key; }
            replacement.sortingLayerID = originalRenderer.sortingLayerID;
            replacement.sortingOrder = originalRenderer.sortingOrder;
            replacement.gameObject.layer = originalRenderer.gameObject.layer;
            originalRenderer.GetPropertyBlock(properties);
            properties.SetTexture("_MainTex", atlas);
            replacement.SetPropertyBlock(properties);

            Color color = originalSprite.color;
            if (color != lastColor)
            {
                lastColor = color;
                for (int i = 0; i < colors.Length; i++) colors[i] = color;
                mesh.colors32 = colors;
            }
            SetVisible(true);
        }
        private void Attach(HeroController currentHero)
        {
            hero = currentHero;
#if SLASH50
            if (bolts!=null) bolts.WatchAttacks(hero);
#endif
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
        }
        private void SetGeometry(Pose pose)
        {
            const float scale = 1f / 64f;
            float x = -pose.AnchorX * scale;
            float y = (pose.AnchorY - pose.Height) * scale;
            float right = x + pose.Width * scale;
            float upper = y + pose.Height * scale;
            vertices[0] = new Vector3(x, y, 0);
            vertices[1] = new Vector3(right, y, 0);
            vertices[2] = new Vector3(x, upper, 0);
            vertices[3] = new Vector3(right, upper, 0);
            float leftUv = (float)pose.X / atlas.width;
            float rightUv = (float)(pose.X + pose.Width) / atlas.width;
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
            replacement.enabled = visible;
            if (visible == hidingOriginal && (!visible || originalRenderer.forceRenderingOff)) return;
            originalRenderer.forceRenderingOff = visible;
            hidingOriginal = visible;
        }

        private void ReleaseHero()
        {
            if (scream != null) scream.UnbindNormal();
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
            lastKey = null;
        }
        private void OnDisable()
        {
#if BOLT49
            if (bolts != null) bolts.Dispose();
            bolts=null;
#endif
#if STAG48
            ReleaseRider();
            riderHandle=-1;
#endif
#if ACQUIRE47
            ReleaseAcquire();
            acquireHandle=-1;
#endif
#if MAGIC46
            ReleaseMagic();
            magicHandle=-1;
#endif
#if DEATH45
            StopDeaths();
#endif
            if (cloak != null) cloak.Dispose();
            cloak = null;
            if (arrival != null) arrival.Dispose();
            arrival = null;
            ReleaseHero();
            if (scream != null) scream.Dispose();
            scream = null;
            if (quake != null) quake.Dispose();
            quake = null;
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



