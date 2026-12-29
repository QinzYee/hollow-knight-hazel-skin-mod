"""Transparent sprite extraction and texture atlas packing."""

from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, distance_transform_edt, label


ROOT = Path(__file__).resolve().parents[1]
ATLAS_WIDTH = 2048


def extract_sprite(sheet, bounds):
    pixels = np.asarray(sheet.crop(bounds)).copy()
    red, green, blue, alpha = pixels.astype(np.int16).transpose(2, 0, 1)
    # Keep the ink contour and its soft edge while clearing stray speckles in
    # the transparent margin. The color check excludes orange render fringes.
    fringe = (red > 195) & (green > blue + 34) & (red > green + 18)
    components, _ = label((alpha >= 104) & ~fringe, structure=np.ones((3, 3)))
    counts = np.bincount(components.ravel())
    counts[0] = 0
    if counts.max() < 1000:
        raise ValueError(f'No gameplay sprite found in {bounds}')
    shape = components == counts.argmax()
    alpha = np.where(binary_dilation(shape, iterations=2) & ~fringe & (alpha >= 24), alpha, 0)
    pixels[:, :, 3] = alpha
    pixels[alpha == 0] = 0
    clean = Image.fromarray(pixels)
    left, top, right, bottom = clean.getbbox()
    if min(left, top, clean.width - right, clean.height - bottom) < 1:
        raise ValueError(f'Sprite meets the measured gutter in {bounds}')
    return clean.crop((left, top, right, bottom)), bounds[0] + left, bounds[1] + top


def write_atlas(output, poses, width=ATLAS_WIDTH, max_height=2048, spacing=5):
    """Pack taller frames first so a wide action pose cannot waste a whole row."""
    rows = {}
    shelves = []
    tiles = {}
    bottom = spacing
    for name, pose, anchor_x, anchor_y in sorted(poses, key=lambda item: -item[1].height):
        if pose.width + spacing * 2 > width:
            raise ValueError(f'Pose is wider than the texture: {name}')
        if name in rows:
            raise ValueError(f'Duplicate pose: {name}')
        # Identical drawings may have different pivots. Pack their pixels once.
        key = (pose.size, pose.tobytes())
        if key not in tiles:
            # Fill gaps on earlier shelves with narrower frames.
            for shelf in shelves:
                if shelf[0] + pose.width + spacing <= width:
                    break
            else:
                shelf = [spacing, bottom]
                shelves.append(shelf)
                bottom += pose.height + spacing
            tiles[key] = tuple(shelf)
            shelf[0] += pose.width + spacing
        rows[name] = (*tiles[key], pose.width, pose.height, anchor_x, anchor_y)
    height = (bottom + 3) // 4 * 4
    if height > max_height:
        raise ValueError('Gameplay poses exceed the supported texture size')
    atlas = Image.new('RGBA', (width, height))
    for name, pose, _, _ in poses:
        atlas.paste(pose, rows[name][:2])
    output.mkdir(parents=True, exist_ok=True)
    atlas.save(output / 'Hazel.png', optimize=True)
    (output / 'Hazel.tsv').write_text(
        ''.join('\t'.join(map(str, (name, *rows[name]))) + '\n' for name, *_ in poses),
        encoding='ascii', newline='\n')


INK = (17, 20, 30, 0)


def outline_layer(art, radius):
    """Outline an RGBA layer that already has sufficient transparent padding."""
    alpha = np.asarray(art.getchannel('A'))
    silhouette = distance_transform_edt(alpha < 104)
    outline = Image.new('RGBA', art.size, INK)
    outline.putalpha(Image.fromarray((np.clip(radius - silhouette, 0, 1) * 255).astype(np.uint8)))
    outline.alpha_composite(art)
    return outline


def ink_sprite(sprite, anchor_x, anchor_y, exterior=4.55, interior=0.52):
    """Strengthen the silhouette and internal ink at gameplay resolution."""
    pad = 6
    art = Image.new('RGBA', (sprite.width + 2 * pad, sprite.height + 2 * pad))
    art.paste(sprite, (pad, pad))
    rgba = np.asarray(art)
    alpha = rgba[:, :, 3]
    outline = outline_layer(art, exterior)

    dark_lines = (rgba[:, :, :3].max(axis=2) < 44) & (alpha >= 190)
    if interior and dark_lines.any():
        inset = distance_transform_edt(~dark_lines)
        contour = Image.new('RGBA', art.size, INK)
        contour.putalpha(Image.fromarray((np.clip(1.65 - inset, 0, 1) * alpha * interior).astype(np.uint8)))
        outline.alpha_composite(contour)
    edge = outline.getbbox()
    return outline.crop(edge), anchor_x + pad - edge[0], anchor_y + pad - edge[1]


def edge_ink_width(sprite):
    """Median opaque edge-to-fill distance in sprite pixels."""
    rgba = np.pad(np.asarray(sprite), ((2, 2), (2, 2), (0, 0)))
    edge = distance_transform_edt(rgba[:, :, 3] >= 152) == 1
    fill = (rgba[:, :, :3].max(axis=2) >= 50) & (rgba[:, :, 3] >= 186)
    return float(np.median(distance_transform_edt(~fill)[edge]))


def match_ink(sprite, anchor_x, anchor_y, reference_width=None):
    width = edge_ink_width(sprite) if reference_width is None else reference_width
    # Keep the idle silhouette as the floor. The transparent edge needs a
    # little more radius than the added distance measured on the solid contour.
    exterior = max(0, min(5.5, 6.15 - width))
    interior = max(0, min(1, (4.5 - width) / 3.0)) * 0.40
    return ink_sprite(sprite, anchor_x, anchor_y, exterior, interior)
