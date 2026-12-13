"""Build both fireball textures at the original tk2d atlas coordinates."""

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pack_superdash import into_atlas
from paint_shade_soul import shade_blast, shade_soul


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "art" / "original-vfx"
ATLAS_SIZE = (2048, 2048)
HIT_TINT = np.array([194, 226, 214], dtype=np.float32) / 255
FLASH_STOPS = (0, .28, .56, .79, 1)
FLASH_COLORS = ((9, 16, 19), (71, 111, 98), (133, 178, 157), (187, 220, 204), (245, 252, 245))
CAST_STOPS = (0, .28, .55, .78, .94, 1)
CAST_COLORS = ((9, 16, 19), (47, 110, 76), (90, 163, 113), (132, 202, 149),
               (174, 230, 188), (240, 253, 240))
STAGES = (
    ("飞行弹体", "Ball"),
    ("施放爆光", "Blast"),
    ("弹体消散", "Ball End"),
    ("命中闪光", "fireball_impact_effect"),
    ("撞墙闪光", "Fireball Wall Impact"),
)


def hit_flash(original):
    pixels = np.array(original)
    pixels[..., :3] = np.rint(pixels[..., :3] * HIT_TINT).astype(np.uint8)
    return Image.fromarray(pixels)


def spell_flash(original, stops=FLASH_STOPS, colors=FLASH_COLORS):
    pixels = np.array(original)
    rgb = pixels[..., :3].astype(np.float32) / 255
    light = .72 * rgb.max(axis=2) + .28 * rgb.mean(axis=2)
    for i, channel in enumerate(zip(*colors)):
        pixels[..., i] = np.rint(np.interp(light, stops, channel))
    return Image.fromarray(pixels)


def projectile(original, bounds):
    pixels = np.array(original)
    rgb = pixels[..., :3].astype(np.float32)
    shade = rgb @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    height, width = shade.shape
    y, x = np.mgrid[:height, :width]
    left, bottom, right, top = bounds
    world_x = left + (x + 0.5) * (right - left) / width
    world_y = top - (y + 0.5) * (top - bottom) / height

    # Subdue the old eye sockets locally and leave the brush streaks on the tail.
    eye_x = 1.57 - world_x
    eye_y = world_y + 0.20
    zone = np.exp(-((eye_x / 0.46) ** 4 + (eye_y / 0.33) ** 4))
    opacity = np.clip((pixels[..., 3].astype(np.float32) - 120) / 100, 0, 1)
    shade += np.maximum(0, 178 - shade) * zone * opacity * 0.98

    tones = (0, 45, 112, 178, 226, 255)
    palette = ((8, 19, 19), (28, 53, 44), (58, 113, 86), (109, 173, 132), (154, 207, 167), (182, 232, 192))
    gel = np.stack([np.interp(shade, tones, channel) for channel in zip(*palette)], axis=2)
    # Let the thin highlight at the shoulder stay pale as the jelly travels.
    gleam = np.exp(-((world_x-1.49)/.58)**2 - ((world_y-.41)/.10)**2)
    gleam *= np.clip((shade-201)/54, 0, 1) * .76
    pixels[..., :3] = np.rint(gel*(1-gleam[..., None]) + (233, 249, 234)*gleam[..., None])

    # The face stays fixed in the sprite's world coordinate system as the tail stretches.
    scale = 3
    marks = Image.new("RGBA", (width * scale, height * scale))
    draw = ImageDraw.Draw(marks)

    def point(px, py):
        return (round((px-left)/(right-left)*width*scale), round((top-py)/(top-bottom)*height*scale))

    def shape(points, fill):
        draw.polygon([point(*p) for p in points], fill=fill)

    def oval(x0, y0, x1, y1, fill):
        draw.ellipse((point(x0, y1), point(x1, y0)), fill=fill)

    ink = (19, 49, 34, 255)
    shape(((0.99, 0.05), (1.31, -0.09), (1.25, -0.20),
           (1.16, -0.24), (1.07, -0.20), (1.02, -0.12)), ink)
    shape(((1.68, 0.04), (1.74, 0.08), (1.73, -0.10), (1.68, -0.19),
           (1.61, -0.19), (1.56, -0.12), (1.55, -0.08)), ink)
    shape(((1.32, -0.37), (1.40, -0.30), (1.51, -0.30),
           (1.53, -0.37), (1.47, -0.36), (1.38, -0.38)), ink)

    # Two flat cream lobes and one cherry read at native scale.
    cream = (218, 224, 183, 255)
    oval(1.12, 0.26, 1.40, 0.39, cream)
    oval(1.28, 0.24, 1.56, 0.37, cream)
    oval(1.26, 0.34, 1.47, 0.52, (173, 57, 62, 255))
    draw.line((point(1.37, 0.48), point(1.42, 0.56)), fill=(91, 47, 37, 255), width=4)

    marks = np.array(marks.resize(original.size, Image.Resampling.LANCZOS), dtype=np.float32)
    mix = (marks[..., 3] / 255 * opacity)[..., None]
    pixels[..., :3] = np.rint(pixels[..., :3] * (1-mix) + marks[..., :3] * mix).astype(np.uint8)
    return Image.fromarray(pixels)


def load_stages():
    data = json.loads((SOURCE / "manifest.json").read_text(encoding="utf-8"))
    rows = next(group for group in data["groups"] if group["id"] == "fireball")["rows"]
    clips = {row["clips"][0]["name"]: row["clips"][0] for row in rows}
    for label, name in STAGES:
        clip = clips[name]
        frames = []
        for frame in clip["frames"]:
            with Image.open(SOURCE / frame["file"]) as image:
                old = image.convert("RGBA")
            if name == "Ball":
                new = projectile(old, frame["worldBounds"])
            elif name == "Blast":
                new = spell_flash(old, CAST_STOPS, CAST_COLORS)
            elif name == "fireball_impact_effect":
                new = hit_flash(old)
            else:
                new = spell_flash(old)
            if old.getchannel("A").tobytes() != new.getchannel("A").tobytes():
                raise ValueError("Fireball alpha changed: " + frame["sprite"])
            frames.append((frame, old, new))
        yield label, name, clip["fps"], frames


def load_shade_stages():
    data = json.loads((SOURCE / "manifest.json").read_text(encoding="utf-8"))
    group = next(group for group in data["groups"] if group["id"] == "fireball")
    clips = {clip["name"]: clip for row in group["rows"] for clip in row["clips"] if clip is not None}
    for title, name in (("飞行弹体", "Ball Lv2"), ("施放爆光", "Blast Lv2")):
        clip = clips[name]
        frames = []
        for beat, info in enumerate(clip["frames"]):
            with Image.open(SOURCE / info["file"]) as image:
                original = image.convert("RGBA")
            art = shade_soul(original, info["worldBounds"], beat) if name == "Ball Lv2" else shade_blast(original, beat)
            if art.getchannel("A").tobytes() != original.getchannel("A").tobytes():
                raise ValueError("Shade Soul alpha changed: " + info["sprite"])
            frames.append((info, original, art))
        yield title, name, clip["fps"], frames


def pack(destination, stages, texture_id=235, filename="GreenJellyFireball.png"):
    atlas = Image.new("RGBA", ATLAS_SIZE)
    occupied = Image.new("1", ATLAS_SIZE)
    for _, _, _, frames in stages:
        for frame, _, painted in frames:
            if "atlasRect" not in frame or not painted.getchannel("A").getbbox():
                continue  # Native hit and transparent frames need no tile.
            if frame["texturePathID"] != texture_id:
                raise ValueError("Unexpected fireball source atlas.")
            x0, y0, x1, y1 = frame["atlasRect"]
            painted = into_atlas(painted, frame["uvCornerOrder"])
            if (x1-x0, y1-y0) != painted.size or occupied.crop((x0, y0, x1, y1)).getbbox():
                raise ValueError("Invalid or overlapping atlas tile: " + frame["sprite"])
            atlas.paste(painted, (x0, y0))
            occupied.paste(1, (x0, y0, x1, y1))
    destination.mkdir(parents=True, exist_ok=True)
    atlas.save(destination / filename, optimize=True)


def preview(destination, stages):
    font = ImageFont.truetype("msyh.ttc", 17)
    title = ImageFont.truetype("msyh.ttc", 30)
    medium = ImageFont.truetype("msyh.ttc", 20)
    tank = (43, 45, 51)
    size = (952, 803)
    poses = []
    base = Image.new("RGB", size, (24, 26, 31))
    draw = ImageDraw.Draw(base)
    draw.text((28, 20), "普通火球 · 绿冻", fill="#faf0df", font=title)
    draw.text((30, 68), "原版轮廓与透明度  /  同阶段并排  /  离线预览", fill="#c5c8cf", font=font)
    for x, label in ((173, "原版"), (558, "绿冻版")):
        draw.text((x, 103), label, fill="#c7e4c8", font=medium)

    for i, (label, name, fps, frames) in enumerate(stages):
        top = 139 + 130*i
        draw.text((29, top+48), label, fill="#e7e7eb", font=font)
        boxes = [f["worldBounds"] for f, _, _ in frames]
        min_x, min_y = min(b[0] for b in boxes), min(b[1] for b in boxes)
        max_x, max_y = max(b[2] for b in boxes), max(b[3] for b in boxes)
        scale = min(76, 321/(max_x-min_x), 108/(max_y-min_y))
        cells = []
        for frame, old, new in frames:
            x0, y0, x1, y1 = frame["worldBounds"]
            left = round(182 + (x0-(min_x+max_x)/2)*scale)
            upper = round(61 + ((min_y+max_y)/2-y1)*scale)
            width = max(1, round((x1-x0)*scale))
            height = max(1, round((y1-y0)*scale))
            pair = []
            for image in (old, new):
                cell = Image.new("RGBA", (363, 122), tank)
                cell.alpha_composite(image.resize((width, height), Image.Resampling.LANCZOS), (left, upper))
                pair.append(cell.convert("RGB"))
            cells.append(pair)
        if name == "fireball_impact_effect":
            fps = 20  # Native Animator advances at 20 fps with a transparent sixth frame.
            cells.insert(5, [Image.new("RGB", (363, 122), tank) for _ in range(2)])
        rep = max(range(len(frames)), key=lambda j: np.asarray(frames[j][1].getchannel("A")).sum())
        poses.append((top, name, fps, cells, rep))

    def compose(ms=None):
        image = base.copy()
        for top, name, fps, cells, rep in poses:
            if ms is None:
                pair = cells[rep]
            else:
                step = int(ms / 1000 * fps)
                if name == "Ball":
                    pair = cells[step % len(cells)]
                else:
                    pair = cells[step] if step < len(cells) else [Image.new("RGB", (363, 122), tank)] * 2
            for x, cell in zip((173, 558), pair):
                image.paste(cell, (x, top))
        return image

    destination.mkdir(parents=True, exist_ok=True)
    compose().save(destination / "Hazel-0.5.9-fireball.png")
    timeline = [compose(ms) for ms in range(0, 1080, 30)]
    timeline[0].save(destination / "Hazel-0.5.9-fireball.gif", save_all=True,
                     append_images=timeline[1:], duration=30, loop=0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--preview", type=Path)
    args = parser.parse_args()
    changes = list(load_stages())
    pack(args.output, changes)
    pack(args.output, load_shade_stages(), 400, "HazelShadeSoul.png")
    if args.preview:
        preview(args.preview, changes)
