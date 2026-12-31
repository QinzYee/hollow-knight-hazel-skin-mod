"""Pack the five drawn cels and check the transition into Dash Down Land."""
import csv
import sys
from pathlib import Path

from PIL import Image

base, target, out = map(Path, sys.argv[1:4])
version = sys.argv[4] if len(sys.argv) > 4 else "73"
source = Image.open(base / "Hazel.png").convert("RGBA")
sheet = Image.open(f"art/dash-down-{version}.png").convert("RGBA")

table = (base / "Hazel.tsv").read_text(encoding="utf-8-sig")
poses = {row[0]: tuple(map(int, row[1:])) for row in csv.reader(table.splitlines(), delimiter="\t")}
with open("docs/v1.0/frames.csv", encoding="utf-8-sig") as frames:
    sequence = [row for row in csv.DictReader(frames) if row["library"] == "20600"
                and row["clip"] in ("Dash Down", "Dash Down Land")]

# Source strip boundaries, height, horizontal offset and lower edge relative
# to the actor pivot. The first pose ends at the feet, the others at the chin.
if version == "74":
    assert sheet.size == (2172, 724)
    cells = [
        (sheet, 0, 420, 98, 8, 81),
        (sheet, 420, 850, 122, 0, 81),
        (sheet, 850, 1280, 150, -12, 89),
        (sheet, 1280, 1720, 160, -10, 88),
        (sheet, 1720, 2172, 150, -7, 87),
    ]
else:
    ends = Image.open("art/dash-down-73-ends.png").convert("RGBA")
    cells = [
        (ends, 0, ends.width // 2, 96, 0, 81),
        (sheet, 380, 710, 99, 0, 86),
        (sheet, 710, 1060, 114, -4, 89),
        (sheet, 1060, 1390, 114, -4, 90),
        (ends, ends.width // 2, ends.width, 114, -4, 91),
    ]
assert len(sequence) == 9
strip_height = 168 if version == "74" else 128
atlas = Image.new("RGBA", (source.width, source.height + strip_height))
atlas.paste(source)
rows = []
for i, (image, left, right, height, center, bottom) in enumerate(cells):
    entry = sequence[i]
    assert entry["clip"] == "Dash Down" and entry["frame"] == str(i)
    key = f"Dash Down|{i}|{entry['sprite']}"
    assert key not in poses
    cell = image.crop((left, 0, right, image.height))
    bounds = cell.getchannel("A").point(lambda a: 255 if a >= 96 else 0).getbbox()
    assert bounds
    cell = cell.crop(bounds)
    width = round(cell.width * height / cell.height)
    cell = cell.resize((width, height), Image.Resampling.LANCZOS)
    x, y = 4 + i * 160, source.height + 4
    assert width < 152 and height <= strip_height - 8
    atlas.paste(cell, (x, y))
    poses[key] = (x, y, width, height, width // 2 - center, height - bottom)
    rows.append("\t".join([key, *map(str, poses[key])]))

atlas.save(target / "Hazel.png")
with (target / "Hazel.tsv").open("a", encoding="utf-8") as stream:
    if not table.endswith("\n"):
        stream.write("\n")
    stream.write("\n".join(rows) + "\n")
atlas = Image.open(target / "Hazel.png")
assert atlas.crop((0, 0, *source.size)).tobytes() == source.tobytes()

preview = Image.new("RGB", (9 * 176, 208), "#495d77")
frames = []
for i, entry in enumerate(sequence):
    key = "|".join(entry[field] for field in ("clip", "frame", "sprite"))
    x, y, w, h, ax, ay = poses[key]
    cell = atlas.crop((x, y, x + w, y + h))
    frame = Image.new("RGB", (176, 208), "#495d77")
    frame.paste(cell, (88 - ax, 104 - ay), cell)
    preview.paste(frame, (i * 176, 0))
    frames.append(frame.resize((352, 416), Image.Resampling.NEAREST))
preview.save(out / "sequence.png")
for duration, name in ((50, "dash"), (250, "dash-slow")):
    frames[0].save(out / (name + ".gif"), save_all=True, append_images=frames[1:],
                   duration=duration, loop=0, disposal=2)
