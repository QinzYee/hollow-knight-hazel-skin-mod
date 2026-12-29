"""Offline proof for the 0.5.48 idle sprite, registered to the original pivot."""
from pathlib import Path
from PIL import Image, ImageDraw
from paint_master import path, oval, pen, S

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'result_show'
INK = '#191620'


def idle_reference():
    folder = ROOT / 'dist/HazelKnight-0.5.48/BepInEx/plugins/HazelKnight'
    for row in (folder / 'Hazel.tsv').read_text().splitlines():
        key, *values = row.split()
        if key == 'idle':
            x, y, width, height, ax, ay = map(int, values)
            assert (width, height, ax, ay) == (137, 269, 55, 265)
            with Image.open(folder / 'Hazel.png') as atlas:
                return atlas.crop((x, y, x+width, y+height)).convert('RGBA')
    raise ValueError('Missing reference idle pose')


def idle_tie(source):
    # Original artwork coordinates. The two clean ends of the cheek seam
    # are (82, 66) and (84, 101). The swept lock goes behind the cheek.
    layer = Image.new('RGBA', (source.width*S, source.height*S))
    p = pen(layer, (0, 0))
    crown = path((86, 89), (92, 81, 101, 77, 110, 78),
                 (119, 78, 125, 84, 128, 91))
    p(crown + [(116, 97), (110, 101), (104, 100), (92, 102), (85, 99)], '#b9b0b6')
    p(path((92, 89), (101, 79, 116, 77, 123, 86),
           (116, 82, 111, 87, 104, 91), (99, 95, 94, 94, 92, 89)), '#d4c7cb')
    p(path((88, 95), (100, 85, 109, 91, 117, 85),
           (115, 93, 106, 98, 99, 99), (93, 100, 90, 99, 88, 95)), '#9f929e')
    p(crown, None, 4.0, INK)
    p(path((105, 94), (111, 94, 116, 91, 118, 88)), None, 1.35, '#786b76')
    p(path((102, 98), (104, 100, 106, 101, 110, 103)), None, 2.2, INK)
    seam = path((81, 65), (85, 68, 90, 75, 90, 82),
                (89, 89, 84, 94, 84, 102))
    p(seam + [(77, 98), (75, 83), (78, 68)], '#f5e5e3')
    p(path((83, 68), (91, 77, 90, 87, 84, 100),
           (83, 95, 89, 81, 83, 68)), '#e9d6d7')
    p(seam, None, 3.0, INK)
    bow = path((90, 86), (92, 79, 101, 77, 108, 81))
    p(bow, None, 5.2, INK)
    p(bow, None, 2.25, '#a55362')
    p(path((96, 88), (96, 84, 99, 81, 101, 81),
           (104, 81, 106, 84, 107, 87)), None, 2.8, INK)
    for x, y, r, mid, shadow in [(107, 89.5, 5.45, '#cc5666', '#a44157'),
                                (96, 92.5, 6.0, '#df6a73', '#bf5161')]:
        p(oval(x, y, r, r), shadow, 2.1, INK)
        p(oval(x-.45, y-.9, r-1.45, r-1.58), mid)
        p(oval(x-1.9, y-2.4, 1.5, .94, -.38), '#ffb6a9')
    plate = layer.resize(source.size, Image.Resampling.LANCZOS)
    result = source.copy()
    # Clear the old fuzzy alpha fringe above the new hairline.
    ImageDraw.Draw(result).polygon([(83, 65), (90, 63), (120, 74), (123, 82),
                                    (116, 82), (108, 80), (90, 84), (86, 76)], fill=(0,0,0,0))
    # Feather the overlap on the pale cheek only.
    import numpy as np
    rgba = np.asarray(plate).copy()
    yy, xx = np.indices(rgba.shape[:2])
    blend = (xx < 84) & (yy > 69) & (yy < 98)
    rgba[blend,3] = (rgba[blend,3] * np.clip((xx[blend]-76)/6,0,1)).round().astype('uint8')
    result.alpha_composite(Image.fromarray(rgba))
    return result


def proof(before, after):
    sheet = Image.new('RGB', (990, 690), '#202b3d')
    d = ImageDraw.Draw(sheet)
    for i, sprite in enumerate((before, after)):
        top = 345*i
        d.rectangle((0,top+38,990,top+339),fill='#51657a')
        d.text((22,top+10), ['0.5.48    /    IDLE','IDLE    /    01'][i], fill='white', font_size=16)
        sheet.paste(sprite,(23,top+54),sprite)
        for left,bg in [(186,'#182435'),(584,'#ebdfd7')]:
            crop = sprite.crop((70,59,134,107)).resize((384,288), Image.Resampling.NEAREST)
            d.rectangle((left,top+45,left+383,top+332),fill=bg)
            sheet.paste(crop,(left,top+45),crop)
    sheet.save(OUT/'Hazel-idle-01-proof.png')


if __name__ == '__main__':
    original = idle_reference()
    pose = idle_tie(original)
    pose.save(OUT/'Hazel-idle-01.png')
    proof(original, pose)

