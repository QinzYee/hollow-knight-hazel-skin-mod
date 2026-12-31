"""Registration of Test 76 Idle clothing on the local mimic sprite collection."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as nd
import UnityPy


# Neck and skirt midpoints in the 152px inspection crops. Keep each pose's
# swing, even where a single animation crosses the upside-down position.
poses=[
(52,48,66,102),(46,44,69,88),(44,45,68,88),(44,45,61,93),
(44,45,68,88),(44,45,55,89),(70,44,55,93),(63,45,85,89),
(36,46,53,86),(44,40,88,33),(43,44,82,62),(42,42,84,52),
(44,43,77,65),(43,44,79,56),(54,70,100,75),(66,77,103,44),
(58,70,101,83),(60,70,104,78),(60,69,105,76),(60,69,105,76),
(67,78,103,47),(66,85,88,42),(64,80,75,38),(71,112,74,54),
(64,105,79,61),(56,75,90,54),(83,91,66,49),(83,85,41,73),
(58,83,98,68),(64,91,94,56),(51,86,88,60),(58,76,105,51),
(83,47,77,94),(51,43,71,93),(59,69,101,74),(57,73,99,84),
(54,75,99,88),(61,82,102,63),(39,82,74,49),(54,77,89,52),
(59,76,101,65),(33,86,66,50),(59,75,95,61),(76,49,67,94),
(46,46,69,94),(48,46,91,77),(53,47,76,94)]

# Measured from the vertical, positive toward screen right. The garment
# follows the head-to-thorax axis, never the free tips of the old cloak.
angles={
    25:15,26:21,27:22,28:20,29:21,30:15,31:7,32:20,33:40,
    34:55,35:54,36:53,37:52,38:54,39:57,40:63,41:68,42:69,
    43:68,44:67,45:77,46:104,47:146,48:175,49:162,50:137,
    0:128,1:130,2:127,3:131,4:9,5:18,6:92,7:91,8:90,
    9:121,10:126,11:123,12:122,13:127,14:125,15:13,16:22,
    17:27,18:21,51:162,52:201}
# Positions relative to the 152 px registration crops. A joint gets two
# segments when the distal and proximal parts point in different directions.
limbs={
    0:[(87,9),(74,40),(69,79),(82,115)],
    1:[(109,19),(89,44),(70,84),(80,134)],
    2:[(108,30),(82,61),(65,100),(91,128)],

    6:[(108,54),(77,70),(49,97),(47,133)],
    7:[(110,51),(98,75),(92,119),(62,110)],
    8:[(111,54),(91,80),(75,124),(50,111)],
    10:[(35,31),(29,60),(39,81),(80,102)],
    11:[(113,32),(108,65),(108,108)],
    39:[(114,110),(89,94),(61,91),(36,108)],
    40:[(114,99),(77,102),(49,113),(43,134)],
    41:[(118,104),(88,95),(68,86),(57,120),(55,134)],
    42:[(116,104),(88,94),(66,87),(56,120),(54,134)],
    43:[(115,99),(89,91),(65,84),(56,116),(53,132)],
    44:[(115,99),(89,91),(65,84),(56,116),(53,132)],
    45:[(114,99),(77,102),(49,113),(43,134)],
    46:[(119,88),(92,91),(84,115),(85,136)],
    47:[(81,11),(64,50),(53,85),(52,126)],


    50:[(19,24),(54,34),(88,33),(136,20)],
    51:[(77,7),(83,40),(95,69),(111,92)],
    52:[(74,14),(87,48),(95,78),(91,119)]}

def place_limb(base,leg_piece,points,u,v):
    for (x0,y0),(x1,y1) in zip(points,points[1:]):
        length=np.hypot(x1-x0,y1-y0)
        part=leg_piece.resize((32,round(length)+9),Image.Resampling.BICUBIC)
        part=part.rotate(np.degrees(np.arctan2(x1-x0,y1-y0)),expand=True,resample=Image.Resampling.BICUBIC)
        base.alpha_composite(part,(round(u+(x0+x1-part.width)/2),round(v+(y0+y1-part.height)/2)))

def assemble(data,game,target,out,ids,idle,gen,version=79):
    env=UnityPy.load(str(game/'sharedassets290.assets'))
    env.typetree_generator=gen
    asset=next(a for a in env.assets if a.name=='sharedassets290.assets')
    defs=asset.objects[92].read_typetree()['spriteDefinitions']
    tex=np.asarray(asset.objects[12].read().image.convert('RGBA'))
    assert tex.shape==(4096,2048,4)
    # Collar through skirt, excluding the weapon and feet.
    garment=np.array(idle.crop((55,98,95,133)))
    for row in range(35):
        garment[row,min(40,28+(row+1)//2):]=0
    uniform=Image.fromarray(garment)
    stalk_piece=data[27][0].crop((50,100,80,139))
    joins={25:(69,119),26:(67,115),27:(64,109),28:(65,109),29:(64,109),30:(62,109),
        31:(68,110),32:(75,114),33:(89,83),34:(87,75),35:(79,74),36:(81,76),
        37:(78,77),38:(81,75),39:(103,110),40:(107,91),41:(110,98),42:(110,96),
        43:(110,97),44:(110,96),45:(108,91),46:(112,66),47:(79,25),48:(77,25),
        49:(62,26),50:(99,40),51:(60,34),52:(65,45),0:(89,34),1:(97,40),2:(100,40),
        3:(101,46),4:(91,119),5:(80,113),6:(116,59),7:(117,61),8:(116,56),
        9:(108,46),10:(99,39),11:(101,53),12:(107,45),13:(91,39),14:(97,52),
        15:(87,116),16:(85,115),17:(90,111),18:(88,111)}
    leg_piece=data[41][0].crop((60,150,90,188))
    # Endpoints follow the same leg in the neighbouring run and reveal frames.
    legs={10:(48,229,83,293),11:(126,243,123,312),
          41:(96,105,76,154),42:(96,105,76,154),
          43:(96,105,76,154),44:(96,105,76,154),
          7:(65+106,94+56,65+95,94+119),
          2:(54+46,169+91,54+75,169+118),
          0:(49+57,190+91,49+84,190+114),
          51:(92+95,171+25,92+111,171+98),52:(141+75,192+74,141+96,192+112)}
    checks=[]
    result={}
    sheet=Image.new('RGB',(8*154,6*154),'#687886')
    chunks=[]
    comparison=Image.new('RGB',(4*304,12*152),'#7890a5')
    full=Image.new('RGB',(6*220,8*168),'#7890a5')
    for j,(i,(nx,ny,hx,hy)) in enumerate(zip(ids,poses,strict=True)):
        im,x,y,name,hz=data[i]
        r,g,b,a=np.array(im,dtype=int).transpose(2,0,1)
        blue=(b-r>11)&(a>65)&(b>40)
        yy,xx=np.where(blue)
        u,v=max(0,(xx.min()+xx.max())//2-76),max(0,(yy.min()+yy.max())//2-76)
        dx,dy=hx-nx,hy-ny
        length=np.hypot(dx,dy)
        if version>=80:
            theta=np.radians(angles[i])
            length=50 if i in (25,26,27,28,29,30,31,32,47,48,49) else 48
            if i in (0,1,2,6,7,8,9,10,11,12,13,14,39,40,41,42,43,44,45,46,51,52):
                nx+=4*np.sin(theta)
                ny+=4*np.cos(theta)
            dx,dy=length*np.sin(theta),length*np.cos(theta)
            hx,hy=nx+dx,ny+dy
        blur=i in (3,4,5,25,26,31,32,33,50)
        width=round(length*1.26)
        layer=uniform.resize((width,round(length)),Image.Resampling.LANCZOS)
        layer=layer.rotate(-np.degrees(np.arctan2(-dx,dy)),expand=True,resample=Image.Resampling.BICUBIC)
        overlay=Image.new('RGBA',im.size)
        overlay.alpha_composite(layer,(int(u+(nx+hx-layer.width)/2),int(v+(ny+hy-layer.height)/2)))
        if blur:overlay=overlay.filter(ImageFilter.GaussianBlur(1.4 if i in (3,25,32,50) else .75))
        # Preserve foreground mandibles, outlines and orange/black body.
        white=(r>145)&(g>145)&(b>145)&(a>70)
        head=nd.binary_dilation(nd.binary_fill_holes(white),iterations=3)
        cloth=(nd.distance_transform_edt(~blue)<(10 if blur else 7.5))&~head
        keep=head|((r>b+12)&(a>30))
        # Preserve the original stalk where it enters the skirt.
        gy,gx=np.indices(a.shape)
        # Occluding front legs pass beside the skirt in these views.
        if i in (41,42,43,44):
            keep|=(gx>=68)&(gx<94)&(gy>143)&(r<28)&(a>90)&~blue
        if i==11:
            keep|=(gx>=119)&(gx<135)&(gy>=310)&(r<28)&(a>90)&~blue
        if i==10:
            keep|=(gx>=78)&(gy>=294)&(r<28)&(a>90)&~blue
        if i in (4,5,15):
            cloth|=(gy>53)&(gy<109)&(abs(gx-u-76)<70)&~head
            keep|=(gy<40)&~blue
            if i==5:
                keep&=~((gx>u+77)&(gy>=39)&~head)
                cloth|=(gx>u+77)&(gy>=39)&(gy<63)&~head
            if i in (4,15):
                keep|=(nd.distance_transform_edt(~white)<5)&~blue
                cloth|=(gy>=42)&(gy<=58)&(gx>u+88)&~head
                keep&=~((gy>=42)&(gx>u+88)&(nd.distance_transform_edt(~white)>5)&~head)
        if i==32:
            cloth|=(gy<53)&(gx>85)&(gx<135)&~head
            keep|=(gy<25)&(gx<100)
            keep|=(gy>=70)&(gx>109)&~blue
        if i in (41,42,43,44):
            cloth|=(gx>=64)&(gx<=104)&(gy>=117)&(gy<146)&~head
        if i==7:
            cloth|=(gx>u+86)&(gx<u+110)&(gy>v+65)&(gy<v+111)&~head
        if i in (4,15):
            keep|=(gy<53)&(gx<u+67)&(nd.distance_transform_edt(~white)<9)&~blue
        if i==48:
            keep|=(gx>=214)&(gx<=236)&(gy>=192)&(gy<272)&~blue
        if i==51:
            cloth|=(gx>u+56)&(gx<u+112)&(gy>v+40)&(gy<v+71)&~head
        if version>=80:
            q,w=gx-u,gy-v
            if i in (41,42,43,44):
                cloth|=(q>48)&(q<69)&(w>102)&(w<121)&~head
                keep&=~((q>48)&(q<69)&(w>102)&(w<121)&~head)
            if i==48:
                cloth|=(q>96)&(q<110)&(w>53)&(w<99)&~head
                keep&=~((q>96)&(q<110)&(w>53)&(w<99)&~head)
            if i==51:
                cloth|=(q>43)&(q<117)&(w>35)&(w<85)&~head
            if i==52:
                cloth|=(q>44)&(q<112)&(w>33)&(w<78)&~head
            if i==50:
                keep|=(w<31)&~blue
                cloth|=(q>46)&(q<90)&(w<56)&(w>27)&~head
            if i in (6,7,8):
                cloth|=(q>78)&(q<109)&(w>53)&(w<95)&~head
            if i in (0,1,2,6,7,8,46,48,49,50,51,52):
                # The faint orange halo is behind the fabric.
                keep&=~((a<155)&(np.asarray(overlay)[:,:,3]>5)&~head)
            if i==49:
                cloth|=(q>=57)&(q<98)&(w>=38)&(w<76)&~head
            if i in (51,52):
                keep&=~(cloth&~head&((a<205)|(r<125)))
                if i==51:
                    cloth|=(q>44)&(q<77)&(w>50)&(w<90)&~head
                    keep&=~(cloth&~head&(q<77)&(w>50))
            if i==46:
                cloth|=(q>33)&(q<64)&(w>45)&(w<67)&~head
            if i in (6,8):
                cloth|=(q>85)&(q<110)&(w>52)&(w<98)&~head
                keep&=~(cloth&~head&(a<145))
        under=np.array(im)
        under[cloth&~keep]=0
        ex,ey=joins[i]
        sx,sy=nx+.62*dx,ny+.62*dy
        patch=stalk_piece.resize((32,round(np.hypot(ex-sx,ey-sy))+9),Image.Resampling.BICUBIC)
        patch=patch.rotate(np.degrees(np.arctan2(ex-sx,ey-sy)),expand=True,resample=Image.Resampling.BICUBIC)
        base=Image.new('RGBA',im.size)
        base.alpha_composite(patch,(round(u+(sx+ex-patch.width)/2),round(v+(sy+ey-patch.height)/2)))
        # Run 10 and 11 expose two different sections of the near leg.
        # Reuse the same intact black limb texture between its endpoints.
        if version>=80 and i in (48,49,51,52):
            if i==48:
                place_limb(base,leg_piece,[(104,20),(110,53),(117,86),(122,116)],u,v)
            # Retain the original articulations at both edges of the exposed stalk.
            if i==49:
                place_limb(base,leg_piece,[(39,22),(47,47),(59,78)],u,v)
            if i==51:
                place_limb(base,leg_piece,[(68,10),(79,45),(84,79)],u,v)
                place_limb(base,leg_piece,[(57,23),(44,51),(29,65)],u,v)

        if version>=80 and i in limbs:
            place_limb(base,leg_piece,limbs[i],u,v)
            if i==50:
                base=base.filter(ImageFilter.GaussianBlur(1.55))
            if i==46:
                place_limb(base,leg_piece,[(39,52),(56,45),(118,54),(143,56)],u,v)
            if i==10:
                place_limb(base,leg_piece,[(44,22),(53,56),(65,78)],u,v)
        elif i in legs:
            x0,y0,x2,y2=legs[i]
            segment=leg_piece.resize((35 if i==7 else 30,round(np.hypot(x2-x0,y2-y0))+6),Image.Resampling.BICUBIC)
            segment=segment.rotate(np.degrees(np.arctan2(x2-x0,y2-y0)),expand=True,resample=Image.Resampling.BICUBIC)
            base.alpha_composite(segment,((x0+x2-segment.width)//2,(y0+y2-segment.height)//2))
        under=np.array(Image.alpha_composite(base,Image.fromarray(under)))
        if version>=80 and i in (0,1,2,6,7,8,10,11,39,40,41,42,43,44,45,46,47,51,52):
            # Preserve the mask rim while letting the leg show through the open jaw.
            keep&=~((a<40)&(np.array(base)[:,:,3]>60)&~white)
            head&=keep
        if version>=80:
            keep&=~((np.asarray(base)[:,:,3]>0)&(a<160)&~head)
        under[keep]=np.array(im)[keep]
        over=np.array(overlay)
        over[keep]=0
        final=Image.alpha_composite(Image.fromarray(under),Image.fromarray(over))
        pixels=np.array(final)
        # Clear the whole detached contour, including its low-alpha fringe.
        labels,num=nd.label(pixels[:,:,3]>80,np.ones((3,3)))
        connected=np.bincount(labels.ravel())[labels]>=280
        solid=(labels!=0)&connected
        edge=nd.distance_transform_edt(~solid)
        near=nd.distance_transform_edt(~blue)<24
        pixels[(edge>1.5)&near&~head&~keep]=0
        assert np.array_equal(pixels[keep],np.array(im)[keep])
        # Remove surviving one-pixel fringes outside the replacement and
        # preserve the soft edge of the original mask.
        core=nd.binary_opening(pixels[:,:,3]>90,iterations=2)
        residue=(nd.distance_transform_edt(~core)>2.4)&near&~keep&~head
        pixels[residue]=0
        labels,num=nd.label(pixels[:,:,3]>90,np.ones((3,3)))
        sizes=np.bincount(labels.ravel())[1:]
        assert np.count_nonzero(sizes>120)==1,(i,sorted(sizes)[-3:])
        if version>=80:
            paths=[limbs[i]] if i in limbs else []
            if i==46: paths.append([(39,52),(56,45),(118,54),(143,56)])
            if i==51: paths.append([(57,23),(44,51),(29,65)])
            if i==48: paths.append([(104,20),(110,53),(117,86),(122,116)])
            for path in paths:
                for start,end in zip(path,path[1:]):
                    xs,ys=np.rint(np.linspace(start,end,100)).astype(int).T
                    opacity=pixels[v+ys,u+xs,3]
                    assert opacity.min()>90,(i,start,end,opacity.min())
                    checks.append((i,start,end,int(opacity.min())))
        final=Image.fromarray(pixels)
        result[i]=(final,x,y)
        crop=final.crop((u,v,u+152,v+152))
        l=j%8*154;t=j//8*154
        sheet.paste(crop,(l,t),crop)
        ImageDraw.Draw(sheet).text((l,t),str(i))
        for side,picture in enumerate((im,final)):
            thumb=picture.crop((u,v,u+152,v+152))
            col=j%4*304+side*152
            row=j//4*152
            comparison.paste(thumb,(col,row),thumb)
            ImageDraw.Draw(comparison).text((col,row),str(i))
        small=final.copy()
        small.thumbnail((216,158))
        col=j%6*220
        row=j//6*168
        full.paste(small,(col,row),small)
        ImageDraw.Draw(full).text((col,row),str(i))
        # Store only differences in bottom-up texture coordinates.
        d=defs[i]
        uv=np.rint(np.array([(p['x'],1-p['y']) for p in d['uvs']])*[2048,4096]).astype(int)
        old=np.array(im)
        new=np.array(final)
        y1,x1=np.where(np.any(old!=new,axis=2))
        assert len(y1)>350 and not np.any(head[y1,x1])
        xy=uv[2]+(x1[:,None]+.5)*(uv[3]-uv[2])/im.width+(y1[:,None]+.5)*(uv[0]-uv[2])/im.height
        X,Y=np.floor(xy).astype(int).T
        assert np.array_equal(tex[Y,X],old[y1,x1])
        chunk=np.empty((len(X),2),dtype='<u4')
        chunk[:,0]=(4095-Y)*2048+X
        chunk[:,1]=np.ascontiguousarray(new[y1,x1]).view('<u4').ravel()
        chunks.append(chunk)
    if version>=80:
        (out/'leg-checks.tsv').write_text('sprite\tfrom\tto\tminAlpha\n'+''.join(
            f'{i}\t{s}\t{e}\t{m}\n' for i,s,e,m in checks),encoding='utf8')
    patch=np.concatenate(chunks)
    assert len(np.unique(patch[:,0]))==len(patch)
    (target/'NoskUniform.bin').write_bytes(patch.tobytes())
    # Decode the packaged deltas back onto a clean copy and verify every cell.
    restored=tex[::-1].copy().view('<u4').reshape(-1)
    decoded=np.fromfile(target/'NoskUniform.bin',dtype='<u4').reshape(-1,2)
    restored[decoded[:,0]]=decoded[:,1]
    assert np.array_equal(restored[patch[:,0]],patch[:,1])
    comparison.save(out/'compare-detail.png')
    full.save(out/'after.png')
    sheet.save(out/'uniform.png')
    return result
