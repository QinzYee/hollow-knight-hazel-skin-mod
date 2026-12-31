"""Repack existing 0.5.58 effect cels only. No legacy body frames."""
import csv,json,sys
from pathlib import Path
from PIL import Image
old,dest,out=map(Path,sys.argv[1:])
base=Path("dist/HazelKnight-1.0.0-test83/BepInEx/plugins/HazelKnight")
groups=json.loads(Path("art/original-vfx/manifest.json").read_text(encoding="utf8"))["groups"]
clips={c["name"]:c for g in groups if g["id"]=="dash" for row in g["rows"] for c in row["clips"] if c}
wake=Image.new("RGBA",(4096,4096))
fx=Image.open(old/"HazelKnightEffects.png").convert("RGBA")
neutral=Image.open(dest/"GreenJellyQuakeNeutral.png").convert("RGBA")
ref=Image.open(old/"GreenJellyQuakeNeutral.png").convert("RGBA")
tiles=[]
for name,count in [("Shadow Dash Burst",13),("Sharp Shadow Impact",5)]:
 frames=clips[name]["frames"]
 assert len(frames)==count
 for i,f in enumerate(frames):
  rect=f["atlasRect"]
  if count==13:
   im=fx.crop(rect)
   assert bool(im.getbbox())==(i<7)
   wake.paste(im,tuple(rect))
  else:
   im=neutral.crop(rect)
   assert im.tobytes()==ref.crop(rect).tobytes() and im.getbbox()
  if im.getbbox():
   op={(0,1,2,3):None,(1,3,0,2):Image.Transpose.ROTATE_90,(2,0,3,1):Image.Transpose.ROTATE_270,(3,1,2,0):Image.Transpose.TRANSVERSE,(0,2,1,3):Image.Transpose.TRANSPOSE}[tuple(f["uvCornerOrder"])]
   q=im.transpose(op) if op is not None else im
   assert q.size==tuple(f["pixelSize"])
   tiles.append(q)
wake.save(dest/"ShadowWake.png")
# Sharp Shadow is a blade on these six frames. Never copy the old uniform or hair.
atlas=Image.open(base/"Hazel.png").convert("RGBA")
page=Image.new("RGBA",(atlas.width,atlas.height+204))
page.paste(atlas)
legacy=Image.open(old/"Hazel.png").convert("RGBA")
rows={k:list(map(int,v)) for k,*v in csv.reader((old/"Hazel.tsv").read_text(encoding="utf-8-sig").splitlines(),delimiter="\t")}
keys={(r[2],int(r[3])):r[7] for r in csv.reader(Path("docs/v1.0/frames.csv").read_text(encoding="utf-8-sig").splitlines()) if r[0]=="20600"}
x,y=4,atlas.height+4
with (dest/"Hazel.tsv").open("ab") as table:
 if not (base/"Hazel.tsv").read_bytes().endswith(b"\n"):table.write(b"\n")
 for down,clip in enumerate(["Shadow Dash Sharp","Shadow Dash Down Sharp"]):
  for n in range(1,4):
   i=n+down
   key=f"{clip}|{i}|{keys[clip,i]}"
   assert "sharp_shade" in key
   u,v,w,h,ax,ay=rows[("shade_down_blade" if down else "shade_blade")+str(n)]
   scale=64/132
   cel=legacy.crop((u,v,u+w,v+h)).resize((round(w*scale),round(h*scale)),Image.Resampling.LANCZOS)
   page.paste(cel,(x,y))
   assert y+cel.height<=page.height and x+cel.width<=page.width
   table.write(("\t".join(map(str,[key,x,y,*cel.size,round(ax*scale),round(ay*scale)-(88 if down else 90)]))+"\n").encode())
   x+=cel.width+8
   tiles.append(cel)
page.save(dest/"Hazel.png")
assert page.crop((0,0,*atlas.size)).tobytes()==atlas.tobytes()
sheet=Image.new("RGBA",(1008,6*160),"#666f83")
for i,q in enumerate(tiles):
 q.thumbnail((326,150))
 sheet.alpha_composite(q,(i%3*336+(336-q.width)//2,i//3*160+(160-q.height)//2))
sheet.save(out/"effects.png")
print("Verified 13 wake slots, 5 identical impacts, 6 blade slots and unchanged Test 83 atlas region")
