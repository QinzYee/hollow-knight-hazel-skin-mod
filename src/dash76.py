"""Dash Down, drawn on the original four-times motion grid."""
import csv
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import motion_v1 as rig
from native_v1 import read_clips
from cool_v1 import cool
from outline_v1 import outline
from inner_ink_v1 import internal

game, target, out = map(Path, sys.argv[1:])
# The historic nail module renders its own review sheets on import.
with TemporaryDirectory() as scratch:
    previous = rig.NATIVE
    rig.NATIVE = Path(scratch)
    import nail_v1 as artist
    rig.NATIVE = previous
rig.school_knit = rig.anchored_uniform = rig.global_fit = rig.dress36 = rig.dress37 = True
clips, raw = read_clips(game, [0, 60, 79, 80])
dash = "Dash Down"
land = "Dash Down Land"
assert clips[dash]["loopStart"] == 2 and len(clips[dash]["frames"]) == 5
assert clips[dash]["fps"] == clips[land]["fps"] == 20

# Eye centres are in local game pixels. At full pitch the eyes touch
# the bottom edge, so the hollow-area detector alone misses both eyes.
heads = [
    (-4, 34, -17, .86, [(-21, 46, 3.4, 6.8), (-3.4, 43.8, 5.8, 8)], "side"),
    (-7, 52, -17, 1.05, [(-22.7, 64.2, 3.6, 6.7), (-1.9, 64.6, 6, 7.2)], "side"),
    (-9, 63, -3, 1, [(-20, 79, 6, 3.7), (4, 78, 6, 3.9)], "dive"),
    (-9, 62, -2, 1, [(-20, 78, 6, 3.7), (4, 77, 6, 3.9)], "dive"),
    (-9, 61, -3, 1, [(-20, 77, 6, 3.7), (4, 76, 6, 3.9)], "dive"),
]
# Torso roll, hem distance and spread, horn projection, curl sweep.
poses = [(-26, 42, 17, .93, 5), (-126, 46, 17, .56, -104),
         (-164, 50, 18, 1, -151), (-174, 51, 18, 1, -169),
         (-168, 49, 18, 1, -160)]
feet = [
    [(-12,32),(9,32),(9,44),(3,48),(1,42),(-4,46),(-10,46),(-8,42)],
    [(-12,34),(10,34),(11,47),(7,51),(3,46),(-3,50),(-9,49)],
    [(-11,40),(10,40),(10,52),(6,55),(2,50),(-3,54),(-9,55)],
    [(-10,40),(11,40),(10,53),(5,57),(1,52),(-4,56),(-9,55)],
    [(-12,39),(10,39),(11,51),(7,55),(2,50),(-4,53),(-10,53)],
]

def render(i):
    cx, cy = heads[i][:2]
    roll, hem, span, depth, lag = poses[i]
    body = Image.new("RGBA", rig.SIZE)
    pen = ImageDraw.Draw(body)
    rig.contour(pen, feet[i], artist.ink)
    if i != 1:  # The head hides the grip during the turn.
        rig.back_grip(pen, 15, 30, 4)
    uniform = Image.new("RGBA", rig.SIZE)
    artist.draw_coat(uniform, "side" if i < 2 else "rear", 13, 0,
                     (0, -14, 14, hem, 0), (-span, span))
    body.alpha_composite(uniform)
    body = body.rotate(-roll, center=rig.point(0, 0), resample=Image.Resampling.BICUBIC)
    frame = Image.new("RGBA", rig.SIZE)
    frame.alpha_composite(body, (cx * rig.S, cy * rig.S))
    # The master curl is one continuous painted layer, anchored at its tie.
    artist.draw_head(frame, heads[i], lag, depth, yaw={0: 0, 1: -9}.get(i))
    frame.save(out / f"master-{i}.png")
    cel = internal(outline(cool(rig.resolve(frame))))
    l, t, r, b = cel.getbbox()
    assert l > 0 and t > 0 and r < 144 and b < 160
    components, count = ndimage.label(np.asarray(cel)[:,:,3] > 127, np.ones((3,3)))
    islands = sorted(np.bincount(components.ravel())[1:], reverse=True)[1:]
    assert sum(islands) <= 4, (i, islands)
    return cel

table = target / "Hazel.tsv"
poses_by_key = {r[0]: tuple(map(int, r[1:])) for r in csv.reader(
    table.read_text(encoding="utf-8-sig").splitlines(), delimiter="\t")}
def key(clip, i):
    return f"{clip}|{i}|{raw[clip, i][3]}"

base = Image.open(target / "Hazel.png").convert("RGBA")
page = Image.new("RGBA", (base.width, base.height + 168))
page.paste(base)
with table.open("a", encoding="utf-8") as stream:
    for i in range(5):
        cell = render(i)
        name = key(dash, i)
        assert name not in poses_by_key
        x, y = 4 + 152*i, base.height + 4
        page.paste(cell, (x, y))
        poses_by_key[name] = (x, y, 144, 160, 72, 54)
        stream.write("\t".join([name, *map(str, poses_by_key[name])]) + "\n")
page.save(target / "Hazel.png")
page = Image.open(target / "Hazel.png")
assert page.crop((0, 0, *base.size)).tobytes() == base.tobytes()

def pair(clip, i):
    a, dx, dy, _ = raw[clip, i]
    x, y, w, h, ax, ay = poses_by_key[key(clip, i)]
    image = Image.new("RGB", (448, 216), "#495d77")
    draw = ImageDraw.Draw(image)
    for side, (sprite, u, v) in enumerate([(Image.fromarray(a), dx, dy),
                                         (page.crop((x,y,x+w,y+h)), -ax, -ay)]):
        center = 112 + 224*side
        draw.line((center-111,104,center+111,104), fill="#60748d")
        draw.line((center,24,center,207), fill="#60748d")
        draw.text((center,10), f"{'HK' if not side else 'Hazel 76'}   {clip} {i:02}",
                  anchor="mm", fill="white")
        image.paste(sprite, (center+u,104+v), sprite)
    return image

motion = [(dash,i) for i in range(5)]
landing = [(land,i) for i in range(4)]
review = [("Fall",5)] + motion + landing + [("Idle",0)]
pairs = {k:pair(*k) for k in review}
sheet = Image.new("RGB",(5*144,432))
for j,k in enumerate(motion):
    for side in (0,1):
        x = 224*side + 40
        sheet.paste(pairs[k].crop((x,0,x+144,216)),(144*j,216*side))
sheet.resize((1440,864),Image.Resampling.NEAREST).save(out/"five.png")
strip = Image.new("RGB",(144*len(review),216))
for j,k in enumerate(review):
    strip.paste(pairs[k].crop((264,0,408,216)),(144*j,0))
strip.save(out/"continuity.png")
for speed in (1,5):
    order = motion + motion[2:]*2 + landing
    frames = [pairs[k].resize((896,432),Image.Resampling.NEAREST) for k in order]
    frames[0].save(out/f"compare-{speed}x.gif",save_all=True,append_images=frames[1:],
                   duration=50*speed,loop=0,disposal=2)
