using UnityEngine;

namespace HazelKnight
{
    internal struct Motion
    {
        public readonly string Name;
        public readonly float X, Y, Scale, Opacity;
        public readonly float? Floor;

        public Motion(string name, float x = 0, float y = 0, float scale = 1, float opacity = 1, float? floor = null)
        {
            Name = name;
            X = x;
            Y = y;
            Scale = scale;
            Opacity = opacity;
            Floor = floor;
        }
    }

    internal sealed class AttackRecovery
    {
        private const float BridgeDuration = 0.05f;
        private bool active, walking;
        private float bridgeLeft, step;

        internal bool Continues(bool walk)
        {
            return active && walking == walk;
        }

        internal Motion Resume(bool walk, float fps, float dt)
        {
            if (!Continues(walk))
            {
                active = true;
                walking = walk;
                bridgeLeft = BridgeDuration;
                step = walk ? 3 : 0;
            }
            else
            {
                float bridgeTime = Mathf.Min(dt, bridgeLeft);
                bridgeLeft -= bridgeTime;
                step = (step + (dt - bridgeTime) * fps) % PoseSelection.GaitLoopLength;
            }
            if (bridgeLeft > 0)
                return new Motion(walk ? "walk2" : "run_ready", floor: PoseSelection.GroundFloor);
            int frame = (int)step + (walk ? 0 : PoseSelection.RunLoopStart);
            return PoseSelection.Gait(walk, frame);
        }

        internal void Reset()
        {
            active = false;
        }
    }

    internal static class PoseSelection
    {
        internal static readonly string[] RequiredPoses = {
            "map_step0", "map_step1", "map_step2", "map_step3", "map_step4", "map_step5",
            "map_step6", "map_step7", "wind0", "wind1", "wind2", "wind3",
            "glance_up", "gaze_up", "glance_down", "gaze_down", "sit_lean", "sit_nod",
            "sit_sleep",
            "wall_open",
            "hit_snap", "hit_arch", "hit_drop", "hit_brace", "weak_low", "weak_draw",
            "weak_high",
            "dash_plant", "dash_rise", "dash_step", "dash_drift",
            "slash_fold", "mid_slash_fold", "reverse_ready", "reverse_hit", "reverse_end", "mid_slash_ready", "mid_slash_follow", "mid_reverse_ready",
            "mid_reverse_hit", "mid_reverse_end", "mid_up_ready", "mid_up_follow", "mid_up_return",
            "stride0", "stride1", "stride2", "stride3", "stride4", "stride5",
            "stride6", "pivot", "turn_catch", "stop_catch", "stop_sway",
            "touch", "cushion", "impact", "crumple", "impact_hold", "stand_up",
            "breath_in1", "breath_in2", "breath_hold", "breath_out1", "breath_out2",
            "idle", "front", "up", "down", "sit", "walk1", "walk2", "walk3", "walk4",
            "run1", "run2", "run_ready", "run_push", "run_brake", "run_settle",
            "spring", "rise", "fall", "land", "dash", "dash_ready", "dash_stream", "dash_brake",
            "down_dash_tip", "down_dash_fast", "down_dash_flow",
            "shade_dash_open", "shade_dash_cast", "shade_dash_fast", "shade_dash_flow", "shade_dash_hold",
            "shade_down_open", "shade_down_dash_tip", "shade_down_dash_fast", "shade_down_dash_flow", "shade_down_exit",
            "shade_blade1", "shade_blade2", "shade_blade3", "shade_down_blade1", "shade_down_blade2", "shade_down_blade3",
            "soul_draw", "soul_burst", "soul_push", "soul_stream", "soul_release", "soul_recover",
            "jump_lift", "jump_float", "fall_tip", "fall_sweep", "fall_flutter", "fall_flare", "wing_return",
            "jump_push", "jump_collect", "jump_tuck", "jump_apex", "fall_release", "air_fall",
            "wing_gather", "wing_tuck", "wing_kick", "wing_extend", "wing_float", "wing_settle", "wing_release",
            "slash_ready", "windup", "slash", "slash_down", "focus",
            "art_great1", "art_great2", "art_great3", "art_great4", "art_great5", "art_great6", "art_great7", "art_great8",
            "art_dash1", "art_dash2", "art_dash3", "art_dash4", "art_dash5",
            "art_cyclone1", "art_cyclone2", "art_cyclone3", "art_cyclone4", "art_cyclone5", "art_cyclone6",
            "art_cyclone7", "art_cyclone8", "art_cyclone9", "art_cyclone10", "art_cyclone11",
            "quake_antic1", "quake_antic2", "quake_antic3", "quake_antic4", "quake_antic5",
            "quake_shadow_antic1", "quake_shadow_antic2", "quake_shadow_antic3", "quake_shadow_antic4", "quake_shadow_antic5",
            "quake_dive1", "quake_dive2", "quake_dive3", "quake_impact", "quake_press", "quake_lift", "quake_stand",
            "quake_shadow_dive1", "quake_shadow_dive2", "quake_shadow_dive3", "quake_shadow_hit",
            "quake_shadow_press", "quake_shadow_surge", "quake_shadow_rebound", "quake_shadow_lift", "quake_shadow_clear",
            "slash_follow", "up_ready", "up_follow", "up_return",
            "down_ready", "down_follow_nail", "down_release", "down_return",
            "dream_draw1", "dream_draw2", "dream_draw3", "dream_draw4",
            "dream_charge1", "dream_charge2", "dream_charge3", "dream_charge4",
            "dream_charge5", "dream_charge6", "dream_charge7",
            "dream_antic1", "dream_antic2", "dream_antic3", "dream_antic4", "dream_antic5",
            "dream_cancel1", "dream_cancel2", "dream_release1", "dream_release2", "dream_recover",
            "focus_bend", "focus_gather", "focus_rebound", "focus_sweep", "focus_flare",
            "pickup_ready", "pickup_bend", "pickup_hold", "pickup_land",
            "pickup_nod", "pickup_lower", "pickup_lean", "pickup_crouch", "pickup_low",
            "pickup_recoil", "pickup_pause", "pickup_flash1", "pickup_flash2", "pickup_flash3",
            "pickup_float", "pickup_fold", "pickup_open", "pickup_drift", "pickup_pulse",
            "pickup_shadow", "pickup_shadow_fade",
            "back", "back_walk", "map", "sit_map", "hurt", "prone", "recover", "raise", "lantern", "kneel",
            "lantern_breath_in1", "lantern_breath_in2", "lantern_breath_hold", "lantern_breath_out1", "lantern_breath_out2",
            "lantern_run1", "lantern_run2", "lantern_run3", "lantern_run4",
            "lantern_run5", "lantern_run6", "lantern_run7", "lantern_run8",
            "wall_hold1", "wall_load", "wall_push", "wall_release",
            "wall_slide1", "wall_slide2", "wall_slide3", "wall_slide4", "wall_impact",
            "swim_entry1", "swim_entry2", "swim_entry3", "swim_entry4",
            "swim_float1", "swim_float2", "swim_float3", "swim_1", "swim_2", "swim_3", "swim_4", "swim_5",
            "sd_grub1", "sd_grub2", "sd_grub3", "sd_grub4", "sd_grub_brake", "sd_crouch1", "sd_crouch2", "sd_crouch3",
            "unn_down1", "unn_down2", "unn_down3", "unn_up1", "unn_up2", "unn_up3",
            "unn_idle1", "unn_idle2", "unn_idle3", "unn_idle4", "unn_idle5",
            "unn_walk1", "unn_walk2", "unn_walk3", "unn_walk4", "unn_walk5", "unn_walk6",
            "unn_walk7", "unn_walk8", "unn_walk9", "unn_walk10",
            "unn_turn1", "unn_turn2", "unn_turn3", "unn_heal1", "unn_heal2", "unn_heal3",
            "scream_open", "scream_hold1", "scream_hold2", "scream_hold3", "scream_release", "scream_air",
            "shriek_burst", "shriek_draw", "shriek_left", "shriek_right", "shriek_release"
        };

        // The first six frames lead into the original clip's seven-frame loop.
        private static readonly string[] RunFrames = {
            "idle", "run_ready", "run_push", "run1", "run2", "stride6",
            "stride0", "stride1", "stride2", "stride3", "stride4", "stride5", "stride6"
        };
        private static readonly string[] SprintFrames = {
            "run_ready", "run_push", "run1", "stride6",
            "stride0", "stride1", "stride3", "stride4", "stride5", "stride6"
        };
        private static readonly string[] WalkCycle = {
            "walk1", "walk2", "walk2", "walk3", "walk4", "walk4", "walk1"
        };

        private static readonly string[] RunStop = { "stop_catch", "run_brake", "stop_sway", "run_settle", "idle", "idle" };
        private static readonly string[] DashStop = { "dash_plant", "dash_rise", "stop_sway", "run_settle" };
        private static readonly string[] DashRun = { "dash_plant", "dash_step", "stride0", "stride1" };
        private static readonly string[] DashAir = { "dash_brake", "dash_drift", "fall_tip", "fall_release" };

        internal static Motion DashExit(int frame, bool airborne, bool moving)
        {
            if (airborne) return new Motion(DashAir[Mathf.Min(frame, DashAir.Length-1)], floor: AirFloor);
            return GroundSequence(moving ? DashRun : DashStop, frame);
        }

        private static readonly string[] DownDash = {
            "quake_antic2", "down_dash_tip", "down_dash_fast", "down_dash_flow", "down_dash_fast"
        };
        private static readonly string[] Recoil = {
            "hit_snap", "hit_arch", "hit_arch", "hurt", "hit_drop", "hit_brace", "land", "stand_up"
        };
        private static readonly string[] MapSteps = {
            "map_step0", "map_step1", "map_step2", "map_step3",
            "map_step4", "map_step5", "map_step6", "map_step7"
        };
        private static readonly string[] Wind = { "wind0", "wind1", "wind2", "wind3", "wind1" };
        private static readonly string[] LookUp = { "glance_up", "gaze_up", "up", "up", "gaze_up", "gaze_up" };
        private static readonly string[] LookDown = { "glance_down", "down", "gaze_down", "gaze_down", "down", "down" };
        private static readonly string[] WeakIdle = {
            "hit_brace", "cushion", "weak_low", "weak_low", "weak_draw", "weak_high",
            "weak_high", "weak_draw", "weak_low", "weak_low", "weak_low", "weak_low"
        };
        private static readonly string[] Landing = { "touch", "cushion", "stand_up" };
        private static readonly string[] HardLanding = {
            "touch", "impact", "crumple", "crumple", "impact_hold", "impact_hold",
            "impact_hold", "cushion", "land", "stand_up"
        };
        private static readonly string[] HeavyLanding = { "impact", "crumple", "impact_hold", "cushion" };
        private static readonly string[] DownDashLand = { "pickup_low", "pickup_recoil", "pickup_lean", "pickup_nod" };
        private static readonly string[] ShadeDash = {
            "shade_dash_open", "shade_dash_cast", "shade_dash_fast", "shade_dash_fast",
            "shade_dash_flow", "shade_dash_cast", "shade_dash_hold"
        };
        private static readonly string[] SharpDash = {
            "shade_dash_open", "shade_blade1", "shade_blade2", "shade_blade3",
            "shade_dash_flow", "shade_dash_cast", "shade_dash_hold"
        };
        private static readonly string[] ShadeDown = {
            "shade_down_open", "shade_down_dash_tip", "shade_down_dash_fast", "shade_down_dash_flow",
            "shade_down_dash_fast", "shade_down_dash_tip", "shade_down_exit"
        };
        private static readonly string[] SharpDown = {
            "shade_down_open", "shade_down_dash_tip", "shade_down_blade1", "shade_down_blade2",
            "shade_down_blade3", "shade_down_dash_tip", "shade_down_exit"
        };
        private static readonly string[] SoulCast = {
            "soul_draw", "soul_burst", "soul_push", "soul_stream", "soul_release", "soul_recover"
        };
        private static readonly string[] SlashFrames = { "slash_ready", "slash_follow", "slash_fold", "reverse_ready", "reverse_ready" };
        private static readonly string[] ReverseFrames = { "reverse_ready", "reverse_hit", "reverse_end", "pivot", "front" };
        private static readonly string[] AirSlash = { "mid_slash_ready", "mid_slash_follow", "mid_slash_fold", "mid_reverse_ready", "mid_reverse_ready" };
        private static readonly string[] AirReverse = { "mid_reverse_ready", "mid_reverse_hit", "mid_reverse_end", "jump_lift", "jump_float" };
        private static readonly string[] AirUp = { "mid_up_ready", "mid_up_follow", "mid_up_follow", "mid_up_return", "mid_up_return" };
        private static readonly string[] WallSlashFrames = { "windup", "slash", "slash_follow" };
        private static readonly string[] GreatSlash = {
            "art_great1", "art_great2", "art_great3", "art_great4", "art_great5", "art_great6", "art_great7", "art_great8"
        };
        private static readonly string[] DashSlash = {
            "art_dash1", "art_dash2", "art_dash3", "art_dash4", "art_dash5"
        };
        private static readonly string[] CycloneStart = { "art_cyclone1", "art_cyclone2", "art_cyclone3" };
        private static readonly string[] CycloneLoop = {
            "art_cyclone4", "art_cyclone5", "art_cyclone6", "art_cyclone7", "art_cyclone8"
        };
        private static readonly string[] CycloneEnd = { "art_cyclone9", "art_cyclone10", "art_cyclone11" };
        private static readonly string[] DreamDraw = { "dream_draw1", "dream_draw2", "dream_draw3", "dream_draw4" };
        private static readonly string[] DreamCharge = {
            "dream_charge1", "dream_charge2", "dream_charge3", "dream_charge4",
            "dream_charge5", "dream_charge6", "dream_charge7"
        };
        private static readonly string[] DreamAntic = {
            "dream_antic1", "dream_antic2", "dream_antic3", "dream_antic4", "dream_antic5"
        };
        private static readonly string[] DreamSlash = {
            "dream_release1", "dream_release1", "dream_release2", "dream_release2",
            "dream_recover", "dream_recover", "dream_recover", "idle", "idle", "idle"
        };
        private static readonly string[] DreamCancel = { "dream_cancel1", "dream_cancel2", "idle" };
        private static readonly string[] FocusFrames = {
            "focus_bend", "focus_bend", "focus", "focus_gather", "focus", "focus_gather", "focus"
        };
        private static readonly string[] FocusHeal = {
            "focus_flare", "focus_sweep", "focus_rebound", "focus_gather", "focus"
        };
        private static readonly string[] FocusEnd = { "focus", "focus_bend", "idle" };
        private static readonly string[] PickupBow = {
            "idle", "pickup_nod", "pickup_lower", "pickup_lean", "pickup_crouch",
            "pickup_low", "pickup_recoil", "pickup_pause"
        };
        private static readonly string[] PickupFlash = { "pickup_flash1", "pickup_flash2", "pickup_flash3", "pickup_pause" };
        private static readonly string[] PickupRise = { "pickup_recoil", "pickup_lean", "pickup_lower", "pickup_nod", "idle" };
        private static readonly string[] PickupStand = { "pickup_hold", "pickup_bend", "pickup_ready", "idle", "idle" };
        private static readonly string[] PickupMagic = {
            "pickup_float", "pickup_fold", "pickup_fold", "pickup_pulse", "pickup_pulse", "pickup_open",
            "pickup_open", "pickup_drift", "pickup_open", "pickup_pulse", "pickup_open"
        };
        private static readonly string[] PickupMagicOpen = {
            "pickup_fold", "pickup_open", "pickup_pulse", "pickup_open", "pickup_drift", "pickup_open",
            "pickup_drift", "pickup_open", "pickup_open"
        };
        private static readonly string[] PickupShadow = {
            "pickup_shadow_fade", "pickup_shadow", "pickup_shadow", "pickup_shadow", "pickup_shadow",
            "pickup_shadow_fade", "pickup_land", "pickup_hold", "pickup_hold"
        };
        private static readonly string[] UpFrames = { "up_ready", "up_follow", "up_follow", "up_return", "up_return" };
        private static readonly string[] DownFrames = {
            "down_ready", "slash_down", "down_follow_nail", "down_release", "down_return", "fall_release"
        };
        private static readonly string[] JumpFrames = {
            "jump_push", "jump_collect", "jump_tuck", "jump_lift", "jump_float", "jump_apex",
            "fall_tip", "fall_release", "fall_sweep", "air_fall", "fall_flutter", "fall_flare"
        };
        private static readonly string[] WingJumpFrames = {
            "wing_gather", "wing_tuck", "wing_kick", "wing_extend",
            "wing_float", "wing_settle", "wing_release", "wing_return"
        };
        private static readonly string[] QuakeAntic = {
            "quake_antic1", "quake_antic2", "quake_antic3", "quake_antic4", "quake_antic5"
        };
        private static readonly string[] QuakeShadowAntic = {
            "quake_shadow_antic1", "quake_shadow_antic2", "quake_shadow_antic3",
            "quake_shadow_antic4", "quake_shadow_antic5"
        };
        private static readonly string[] QuakeDive = { "quake_dive1", "quake_dive2", "quake_dive3" };
        private static readonly string[] QuakeShadowDive = { "quake_shadow_dive1", "quake_shadow_dive2", "quake_shadow_dive3" };
        private static readonly string[] QuakeLand = {
            "quake_impact", "quake_press", "quake_press", "quake_press", "quake_press", "quake_press",
            "quake_lift", "quake_stand", "idle"
        };
        private static readonly string[] QuakeShadowLand = {
            "quake_shadow_hit", "quake_shadow_press", "quake_shadow_press", "quake_shadow_surge",
            "quake_shadow_surge", "quake_shadow_surge", "quake_shadow_rebound", "quake_shadow_rebound",
            "quake_shadow_lift", "quake_shadow_lift", "quake_shadow_clear", "quake_stand", "quake_stand", "idle"
        };
        private static readonly string[] WallSlideFrames = { "wall_slide1", "wall_slide2", "wall_slide3", "wall_slide4" };
        private static readonly string[] WallJump = {
            "wall_push", "wall_release", "wall_open", "jump_lift", "jump_lift",
            "jump_float", "jump_float", "jump_apex", "jump_apex"
        };
        private static readonly string[] SuperDashFrames = { "sd_grub1", "sd_grub2", "sd_grub3", "sd_grub4" };
        private static readonly string[] SuperDashCharge = {
            "sd_crouch1", "sd_crouch1", "sd_crouch2", "sd_crouch3", "sd_crouch2", "sd_crouch3", "sd_crouch3", "sd_crouch3"
        };
        private static readonly string[] SuperDashChargeEnd = { "sd_crouch3", "sd_crouch2", "sd_crouch1", "spring" };
        private static readonly string[] SuperDashBrake = {
            "sd_grub_brake", "sd_grub_brake", "jump_tuck", "jump_tuck", "jump_tuck",
            "fall_release", "fall_release", "air_fall"
        };
        private static readonly string[][] UnnIdle = UnnVariants("unn_idle", 5);
        private static readonly string[][] UnnWalk = UnnVariants("unn_walk", 10);
        private static readonly string[][] UnnTurn = UnnVariants("unn_turn", 3);
        private static readonly string[][] UnnHeal = UnnVariants("unn_heal", 3);
        private static readonly string[] UnnDown = { "focus_bend", "unn_down1", "unn_down2", "unn_down3" };
        private static readonly string[] UnnUp = { "unn_up1", "unn_up2", "unn_up3", "focus_bend" };
        private static readonly string[] ScreamFrames = {
            "scream_open", "scream_hold1", "scream_hold2", "scream_hold3",
            "scream_hold1", "scream_hold2", "scream_hold3"
        };
        private static readonly float[] ScreamShake = { 0, .018f, -.013f, .012f, -.016f, .016f, -.009f };
        private static readonly string[] ShriekFrames = {
            "shriek_burst", "shriek_draw", "shriek_left", "shriek_right",
            "shriek_draw", "shriek_left", "shriek_right"
        };
        private static readonly string[] SurfaceEntry = {
            "swim_entry1", "swim_entry2", "swim_entry2", "swim_entry3", "swim_entry4", "swim_entry4", "swim_float1"
        };
        private static readonly float[] SurfaceDip = { -0.27f, -0.25f, -0.18f, -0.11f, -0.045f, -0.012f, 0 };
        private static readonly string[] SurfaceFloat = { "swim_float1", "swim_float2", "swim_float3", "swim_float3", "swim_float2", "swim_float1" };
        private static readonly string[] SurfaceStroke = { "swim_1", "swim_2", "swim_3", "swim_4", "swim_5" };
        private static readonly float[] StrokeLift = { 0, 0.018f, 0.032f, 0.025f, 0.008f };
        private const float SwimFloor = -1.16f;
        private const float WallFloor = -1.43f;
        private const float WallOffset = -0.10f;
        // The stock sprite bounds change at the cuffs and feet. Airborne
        // replacement drawings share a pivot instead of following those edges.
        private const float AirFloor = -1.375f;
        private const float SuperDashFloor = -1.23f;
        internal const float GroundFloor = -1.40625f;
        internal const int RunLoopStart = 6;
        internal const int GaitLoopLength = 7;

        internal static Motion Gait(bool walking, int frame)
        {
            return new Motion((walking ? WalkCycle : RunFrames)[frame], floor: GroundFloor);
        }

        internal static Motion ScreamAir()
        {
            return new Motion("scream_air", floor: AirFloor);
        }

        internal static Motion ScreamAntic(int frame)
        {
            return new Motion(frame == 0 ? "scream_air" : "scream_open", floor: AirFloor);
        }

        internal static bool IsGroundStrike(string clip)
        {
            return clip == "Slash" || clip == "SlashAlt" || clip == "UpSlash";
        }

        internal static bool SupportsCollection(string collection, string clip)
        {
            if (collection == "Knight" || clip == "Sprint") return true;
            if (collection == "Knight Slug Cln")
                return clip.StartsWith("Slug ", System.StringComparison.Ordinal);
            if (collection != "Knight Dream Gate Cln") return false;
            switch (clip)
            {
                case "DG Set Charge": case "DG Set End": case "DG Warp Charge":
                case "DG Warp Cancel": case "DG Warp": case "DG Warp In":
                    return true;
                default:
                    return false;
            }
        }

        internal static bool IsAttackTail(string clip, int frame)
        {
            if (!IsGroundStrike(clip)) return false;
            // Moving attacks may resume their stride once the blade is hidden.
            return frame >= (clip == "UpSlash" ? UpFrames.Length : 3);
        }

        internal const float BreathPeriod = 2.30f;
        private static readonly string[] BreathFrames = {
            "idle", "breath_in1", "breath_in2", "breath_hold", "breath_out1", "breath_out2"
        };
        private static readonly string[] LanternBreathFrames = {
            "lantern", "lantern_breath_in1", "lantern_breath_in2", "lantern_breath_hold",
            "lantern_breath_out1", "lantern_breath_out2"
        };
        private static readonly string[] LanternRunFrames = {
            "lantern_run1", "lantern_run2", "lantern_run3", "lantern_run4",
            "lantern_run5", "lantern_run6", "lantern_run7", "lantern_run8"
        };
        private static readonly float[] BreathEnds = { 0.46f, 0.60f, 0.82f, 1.23f, 1.48f, 1.68f };

        internal static Motion Breathe(float seconds, bool lantern)
        {
            var frames = lantern ? LanternBreathFrames : BreathFrames;
            float phase = seconds % BreathPeriod;
            for (int i = 0; i < BreathEnds.Length; i++)
                if (phase < BreathEnds[i]) return new Motion(frames[i], floor: GroundFloor);
            return new Motion(frames[0], floor: GroundFloor);
        }

        internal static Motion QuakeCharge(int frame, bool shadow)
        {
            string[] poses = shadow ? QuakeShadowAntic : QuakeAntic;
            return new Motion(poses[Mathf.Min(frame, poses.Length - 1)], floor: AirFloor);
        }

        public static Motion Select(string clip, int frame, int count, string sprite, float unnCrawlPhase = 0f, bool airborne = false)
        {
            var phase = frame / (float)Mathf.Max(1, count - 1);
            switch (clip)
            {
                case "Idle":
                    return new Motion("idle", floor: GroundFloor);
                case "Idle Wind": return GroundSequence(Wind, frame);
                case "Run": return Gait(false, frame % RunFrames.Length);
                case "Sprint": return GroundSequence(SprintFrames, frame);
                case "Walk": return Gait(true, frame % WalkCycle.Length);
                case "Run To Idle": return new Motion(RunStop[Mathf.Min(frame, RunStop.Length - 1)], floor: -1.40625f);
                case "Airborne": return new Motion(JumpFrames[Mathf.Min(frame, JumpFrames.Length - 1)], floor: AirFloor);
                case "Double Jump":
                    return new Motion(WingJumpFrames[Mathf.Min(frame, WingJumpFrames.Length - 1)], floor: AirFloor);
                case "Fall": return new Motion(JumpFrames[6 + Mathf.Min(frame, 5)], floor: AirFloor);
                case "Land": return GroundSequence(Landing, frame);
                case "HardLand": return GroundSequence(HardLanding, frame);
                case "Super Hard Land": return GroundSequence(HeavyLanding, frame);
                case "Dash Down Land":
                    return new Motion(DownDashLand[Mathf.Min(frame, DownDashLand.Length - 1)], floor: GroundFloor);
                case "Dash Down":
                    return new Motion(DownDash[Mathf.Min(frame, DownDash.Length - 1)], floor: AirFloor);
                case "Dash":
                    return frame < 2 ? new Motion("dash_ready", floor: -1.40625f) :
                        new Motion(frame % 4 < 2 ? "dash_stream" : "dash", x: -0.09f, floor: -1.40625f);
                case "SD Dash":
                    return new Motion(SuperDashFrames[frame % SuperDashFrames.Length], x: -0.09f, floor: SuperDashFloor);
                case "SD Air Brake":
                    return new Motion(SuperDashBrake[Mathf.Min(frame, SuperDashBrake.Length - 1)],
                        floor: frame < 2 ? SuperDashFloor : AirFloor);
                case "SD Hit Wall": return new Motion("wall_impact", x: WallOffset, floor: WallFloor);
                case "SD Charge Ground":
                    return new Motion(SuperDashCharge[Mathf.Min(frame, SuperDashCharge.Length - 1)], floor: GroundFloor);
                case "SD Charge Ground End":
                    return new Motion(SuperDashChargeEnd[Mathf.Min(frame, SuperDashChargeEnd.Length - 1)], floor: GroundFloor);
                case "Slug Down":
                    return frame < UnnDown.Length ? GroundSequence(UnnDown, frame) : GroundSequence(UnnIdle[0], frame - UnnDown.Length);
                case "Slug Up":
                    return GroundSequence(UnnUp, frame);
                case "Slug Idle": case "Slug Idle B": case "Slug Idle S": case "Slug Idle BS":
                    return GroundSequence(UnnIdle[UnnStyle(clip)], frame);
                case "Slug Walk": case "Slug Walk Quick": case "Slug Walk S": case "Slug Walk S Quick":
                case "Slug Walk B": case "Slug Walk B Quick": case "Slug Walk BS": case "Slug Walk BS Quick":
                    return UnnCrawl(UnnStyle(clip), unnCrawlPhase);
                case "Slug Turn": case "Slug Turn Quick": case "Slug Turn S": case "Slug Turn S Quick":
                case "Slug Turn B": case "Slug Turn B Quick": case "Slug Turn BS": case "Slug Turn BS Quick":
                    int style = UnnStyle(clip);
                    var turn = UnnTurn[style];
                    return frame < turn.Length ? GroundSequence(turn, frame) :
                        UnnCrawl(style, unnCrawlPhase);
                case "Slug Burst": case "Slug Burst B": case "Slug Burst S": case "Slug Burst BS":
                    int healStyle = UnnStyle(clip);
                    var heal = UnnHeal[healStyle];
                    return frame < heal.Length ? GroundSequence(heal, frame) : GroundSequence(UnnIdle[healStyle], frame - heal.Length);
                case "Shadow Dash":
                    return new Motion(ShadeDash[Mathf.Min(frame, ShadeDash.Length - 1)], floor: GroundFloor);
                case "Shadow Dash Sharp":
                    return new Motion(SharpDash[Mathf.Min(frame, SharpDash.Length - 1)], floor: GroundFloor);
                case "Shadow Dash Down":
                    return new Motion(ShadeDown[Mathf.Min(frame, ShadeDown.Length - 1)], floor: AirFloor);
                case "Shadow Dash Down Sharp":
                    return new Motion(SharpDown[Mathf.Min(frame, SharpDown.Length - 1)], floor: AirFloor);
                case "Dash To Idle": return DashExit(frame, airborne, false);
                case "Slash": case "SlashAlt":
                    if (airborne)
                        return Strike(clip == "Slash" ? AirSlash : AirReverse, frame, "air_fall", -0.025f, AirFloor);
                    return Strike(clip == "Slash" ? SlashFrames : ReverseFrames, frame, "idle", -0.025f, GroundFloor);
                case "Wall Slash":
                    return frame < WallSlashFrames.Length ? Strike(WallSlashFrames, frame, "wall_hold1", -0.06f, WallFloor)
                        : new Motion("wall_hold1", x: WallOffset, floor: WallFloor);
                case "UpSlash":
                    return airborne ? Strike(AirUp, frame, "air_fall", .015f, AirFloor)
                        : Strike(UpFrames, frame, "idle", .015f, GroundFloor);
                case "DownSlash": return Strike(DownFrames, frame, "air_fall", 0, AirFloor);
                case "NA Big Slash": return NailArt(GreatSlash, frame);
                case "NA Dash Slash": return NailArt(DashSlash, frame);
                case "NA Cyclone Start": return NailArt(CycloneStart, frame);
                case "NA Cyclone": return NailArt(CycloneLoop, frame);
                case "NA Cyclone End": return NailArt(CycloneEnd, frame);
                case "DN Start":
                    return new Motion(DreamDraw[Mathf.Min(frame, DreamDraw.Length - 1)], floor: GroundFloor);
                case "DN Charge":
                    return new Motion(DreamCharge[Mathf.Min(frame, DreamCharge.Length - 1)], floor: GroundFloor);
                case "DN Slash Antic":
                    return new Motion(DreamAntic[Mathf.Min(frame, DreamAntic.Length - 1)], floor: GroundFloor);
                case "DN Cancel":
                    return new Motion(DreamCancel[Mathf.Min(frame, DreamCancel.Length - 1)], floor: GroundFloor);
                case "DN Slash":
                    return new Motion(DreamSlash[Mathf.Min(frame, DreamSlash.Length - 1)], floor: GroundFloor);
                case "DG Set Charge": case "DG Warp Charge":
                    return new Motion(frame < 2 ? "windup" : "kneel", floor: GroundFloor);
                case "DG Set End": case "DG Warp Cancel":
                    return new Motion(frame == 0 ? "kneel" : "idle", floor: GroundFloor);
                case "DG Warp":
                    return new Motion("kneel", opacity: 1 - phase, floor: GroundFloor);
                case "DG Warp In":
                    return new Motion(phase < .8f ? "kneel" : "idle", opacity: Mathf.Min(1f, phase * 2), floor: GroundFloor);
                case "Focus":
                    return new Motion(FocusFrames[Mathf.Min(frame, FocusFrames.Length - 1)], floor: GroundFloor);
                case "Focus Get":
                    return new Motion(frame < 6 ? FocusHeal[Mathf.Max(0, frame - 1)]
                        : FocusFrames[Mathf.Min(frame - 4, FocusFrames.Length - 1)], floor: GroundFloor);
                case "Focus Get Once":
                    return new Motion(FocusHeal[Mathf.Min(frame, FocusHeal.Length - 1)], floor: GroundFloor);
                case "Focus End":
                    return new Motion(FocusEnd[Mathf.Min(frame, FocusEnd.Length - 1)], floor: GroundFloor);
                case "LookUp": case "Look At King": return GroundSequence(LookUp, frame);
                case "LookDown": return GroundSequence(LookDown, frame);
                case "LookUpEnd": case "LookUpToIdle":
                    return new Motion(frame == 0 ? "glance_up" : "idle", floor: GroundFloor);
                case "LookDownEnd": case "LookDownToIdle":
                    return new Motion(frame == 0 ? "glance_down" : "idle", floor: GroundFloor);
                case "Sit": return new Motion(frame == 0 ? "land" : frame == 1 ? "sit_lean" : "sit");
                case "Sit Idle": return new Motion("sit");
                case "Sit Lean": return new Motion(frame == 0 ? "sit" : frame == 1 ? "sit_lean" : "sit_nod");
                case "Sit Fall Asleep": return new Motion(frame == 0 ? "sit_nod" : "sit_sleep");
                case "Sitting Asleep": return new Motion("sit_sleep");
                case "Wake": case "Wake To Sit": case "Respawn Wake": case "Get Off":
                    // Respawn may hold the first sleeping frame for a long time.
                    switch (sprite)
                    {
                        case "wake0000": return new Motion("sit_sleep");
                        case "wake0001": return new Motion("sit_nod");
                        case "wake0002": case "sit0003": return new Motion("sit_lean");
                        case "sit0004": case "land0000": return new Motion("land");
                        case "land0001": return new Motion("stand_up");
                        case "land0002": return new Motion("idle");
                        default: return new Motion("sit");
                    }
                case "Prostrate": return new Motion("prone");
                case "Wake Up Ground": case "Prostrate Rise": case "Hazard Respawn": case "GetUpToIdle":
                    return new Motion(sprite == "idle_still_020000" ? "idle" : phase < 0.57f ? "prone" : phase < 0.84f ? "recover" : "land");
                case "ToProne": return new Motion(phase < 0.33f ? "hurt" : "prone");
                case "Dreamer Land": case "DJ Get Land":
                    return new Motion(frame < 2 ? "pickup_land" : "pickup_hold", floor: GroundFloor);
                case "Dreamer Lift":
                    return new Motion(frame < 2 ? "spring" : "rise", floor: AirFloor);
                case "Death": case "Spike Death": case "Spike Death Antic": case "Acid Death": case "Death Dream":
                    return new Motion(phase < 0.24f ? "hurt" : "prone", opacity: phase > 0.82f ? Mathf.Max(0, (1 - phase) / 0.18f) : 1);
                case "Death Head Normal": case "Death Head Cracked": return default(Motion);
                case "Recoil":
                    if (airborne && frame >= 5) return new Motion(frame == 5 ? "hit_drop" : "air_fall", floor: AirFloor);
                    return new Motion(Recoil[Mathf.Min(frame, Recoil.Length-1)], floor: airborne ? AirFloor : GroundFloor);
                case "Stun": return new Motion("hurt", y: .035f);
                case "Idle Hurt": return GroundSequence(WeakIdle, frame);
                case "Turn": case "TurnToIdle":
                    return new Motion(frame == 0 ? "pivot" : frame == 1 ? "turn_catch" : "idle", floor: GroundFloor);
                case "TurnToBG": case "TurnFromBG":
                    return new Motion(frame == 1 ? "front" : ((frame > 1) == (clip == "TurnToBG") ? "back" : "idle"));
                case "Enter": return new Motion(phase < 0.18f ? "back" : "back_walk", scale: 1 - phase * 0.10f);
                case "Exit": case "Exit Door To Idle": return new Motion(phase < 0.28f ? "front" : "idle");
                case "Sit Map Open": return new Motion(frame == 0 ? "sit_lean" : "sit_map");
                case "Sit Map Close": return new Motion(frame < 3 ? "sit_map" : frame == 3 ? "sit_lean" : "sit");
                case "Map Walk": return GroundSequence(MapSteps, frame);
                case "Map Open": case "Map Idle": case "Map Turn": case "Map Update":
                    return new Motion("map");
                case "Map Away": return new Motion(frame == 0 ? "map" : "idle");
                case "Lantern Idle": return new Motion("lantern", floor: GroundFloor);
                case "Lantern Run": return new Motion(LanternRunFrames[frame % LanternRunFrames.Length], floor: GroundFloor);
                case "Wall Slide":
                    return new Motion(WallSlideFrames[frame % WallSlideFrames.Length], x: WallOffset, floor: WallFloor);
                case "SD Wall Charge":
                    return new Motion(frame >= WallSlideFrames.Length ? "wall_load" : WallSlideFrames[frame],
                        x: WallOffset, floor: WallFloor);
                case "Walljump":
                    return new Motion(WallJump[Mathf.Min(frame, WallJump.Length-1)],
                        floor: frame < 2 ? WallFloor : AirFloor);
                case "Surface In":
                    return EnterWater(Mathf.Min(frame, SurfaceEntry.Length - 1));
                case "Surface Idle":
                    return FloatOnWater(frame - 1);
                case "Surface InToIdle":
                    return frame < SurfaceEntry.Length ? EnterWater(frame) : FloatOnWater(frame - SurfaceEntry.Length);
                case "Surface InToSwim":
                    return frame < 4 ? EnterWater(frame + 2) : SwimStroke(frame - 4);
                case "Surface Swim":
                    return SwimStroke(frame);
                case "Quake Antic":
                    return QuakeCharge(frame, false);
                case "Quake Fall": return new Motion(QuakeDive[frame % QuakeDive.Length], floor: AirFloor);
                case "Quake Fall 2": return new Motion(QuakeShadowDive[frame % QuakeShadowDive.Length], floor: AirFloor);
                case "Quake Land":
                    return new Motion(QuakeLand[Mathf.Min(frame, QuakeLand.Length - 1)], floor: GroundFloor);
                case "Quake Land 2":
                    return new Motion(QuakeShadowLand[Mathf.Min(frame, QuakeShadowLand.Length - 1)], floor: GroundFloor);
                case "Fireball Antic": return new Motion("spring");
                case "Fireball1 Cast": return new Motion("dash", x: -0.04f, scale: 0.93f);
                case "Fireball2 Cast":
                    return new Motion(SoulCast[Mathf.Min(frame, SoulCast.Length - 1)], floor: -1.28f);
                case "Scream": return Scream(frame, AirFloor);
                case "Scream 2 Get":
                    if (frame == count - 1) return new Motion("scream_release", floor: GroundFloor);
                    return Scream(frame < ScreamFrames.Length ? frame : 4 + (frame - ScreamFrames.Length) % 3,
                        GroundFloor);
                case "Scream End": return new Motion("scream_release", floor: AirFloor);
                case "Scream Start": return ScreamAntic(frame);
                case "Scream 2": return new Motion(ShriekFrames[Mathf.Min(frame, ShriekFrames.Length - 1)],
                    floor: AirFloor);
                case "Scream End 2": return new Motion("shriek_release", floor: AirFloor);
                case "Collect Normal 1": return GroundSequence(PickupBow, frame);
                case "Collect Normal 2": return GroundSequence(PickupFlash, frame);
                case "Collect Normal 3": return GroundSequence(PickupRise, frame);
                case "Collect Magical 1": return new Motion("pickup_float", floor: GroundFloor);
                case "Collect Magical 2": case "Collect Heart Piece": return GroundSequence(PickupMagic, frame);
                case "Collect Magical 3": case "Collect Magical 3b": return GroundSequence(PickupMagicOpen, frame);
                case "Collect Magical Fall":
                    return new Motion(frame < 2 ? "pickup_fold" : "air_fall", floor: GroundFloor);
                case "Collect Magical Land":
                    return new Motion(frame == 0 ? "pickup_land" : "pickup_hold", floor: GroundFloor);
                case "Collect Heart Piece End":
                    return new Motion(frame == 0 ? "pickup_open" : "pickup_fold", floor: GroundFloor);
                case "Collect Shadow": return GroundSequence(PickupShadow, frame);
                case "Collect SD 1":
                    return new Motion(frame < 2 ? "pickup_ready" : "pickup_hold", floor: GroundFloor);
                case "Collect SD 2":
                    return new Motion(frame < 3 ? "pickup_fold" : "pickup_open", floor: GroundFloor);
                case "Collect SD 3": return new Motion("dash_stream", floor: GroundFloor);
                case "Collect SD 4":
                    return new Motion(frame < 2 ? "pickup_land" : "pickup_hold", floor: GroundFloor);
                case "Collect Acid":
                    if (frame < 5) return new Motion("pickup_hold", floor: GroundFloor);
                    return GroundSequence(PickupStand, frame - 5);
                case "Collect StandToIdle": return GroundSequence(PickupStand, frame);
                case "Challenge Start": return new Motion(frame < 5 ? "up" : "raise", floor: GroundFloor);
                case "Challenge End":
                    return new Motion(phase < 0.65f ? "raise" : "idle");
                case "Collect SD 1 Back": return new Motion("back");
                case "Roar Lock": return new Motion("hurt");
                default:
                    if (sprite.StartsWith("idle_", System.StringComparison.Ordinal)) return new Motion("idle");
                    // Some idle, crystal and attack effect clips share the Knight atlas.
                    return default(Motion);
            }
        }

        private static Motion GroundSequence(string[] frames, int frame)
        {
            return new Motion(frames[Mathf.Min(frame, frames.Length - 1)], floor: GroundFloor);
        }

        private static string[][] UnnVariants(string prefix, int count)
        {
            string[] suffixes = { "", "_shell", "_spore", "_both" };
            var poses = new string[suffixes.Length][];
            for (int style = 0; style < suffixes.Length; style++)
            {
                var frames = new string[count];
                for (int i = 0; i < count; i++)
                    frames[i] = prefix + (i + 1) + suffixes[style];
                poses[style] = frames;
            }
            return poses;
        }

        private static int UnnStyle(string clip)
        {
            // The native focus FSM appends B for Baldur Shell, S for Spore Shroom,
            // and Quick for the faster turn and crawl clips.
            int last = clip.Length - 1;
            if (clip.EndsWith(" Quick", System.StringComparison.Ordinal))
                last -= " Quick".Length;
            if (clip[last] == 'S') return clip[last - 1] == 'B' ? 3 : 2;
            return clip[last] == 'B' ? 1 : 0;
        }

        internal static float AdvanceUnnCrawl(string clip, int frame, float phase, float dt)
        {
            if (!clip.StartsWith("Slug Walk", System.StringComparison.Ordinal) &&
                !(frame >= UnnTurn[0].Length && clip.StartsWith("Slug Turn", System.StringComparison.Ordinal)))
                return -1f;
            if (phase < 0f) return 0f;
            // Pace the artwork independently of the native five- and six-frame crawl loops.
            float period = clip.EndsWith(" Quick", System.StringComparison.Ordinal) ? .36f : .65f;
            return (phase + dt / period) % 1f;
        }

        private static Motion UnnCrawl(int style, float phase)
        {
            var walk = UnnWalk[style];
            return GroundSequence(walk, (int)(phase * walk.Length));
        }

        private static Motion NailArt(string[] frames, int frame)
        {
            return new Motion(frames[Mathf.Min(frame, frames.Length - 1)], floor: GroundFloor);
        }

        private static Motion Scream(int frame, float floor)
        {
            int beat = Mathf.Min(frame, ScreamFrames.Length - 1);
            return new Motion(ScreamFrames[beat], x: ScreamShake[beat],
                y: Mathf.Abs(ScreamShake[beat]) * .78f, floor: floor);
        }

        private static Motion Strike(string[] frames, int frame, string rest, float x, float? floor)
        {
            string name = frame < frames.Length ? frames[frame] : rest;
            return new Motion(name, x: frame == 1 || frame == 2 ? x : 0, floor: floor);
        }

        private static Motion EnterWater(int frame)
        {
            return new Motion(SurfaceEntry[frame], y: SurfaceDip[frame], floor: SwimFloor);
        }

        private static Motion FloatOnWater(int frame)
        {
            return new Motion(SurfaceFloat[Mathf.Max(0, frame) % SurfaceFloat.Length], floor: SwimFloor);
        }

        private static Motion SwimStroke(int frame)
        {
            int stroke = frame % SurfaceStroke.Length;
            return new Motion(SurfaceStroke[stroke], y: StrokeLift[stroke], floor: SwimFloor);
        }
    }
}
