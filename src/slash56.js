// Contact sheet importer. Slot order is defined by the native clips, never the OCR labels.
async function pack(clips){
 const load=path=>new Promise((ok,fail)=>{const im=new Image();im.onload=()=>ok(im);im.onerror=()=>fail(Error(path));im.src=path});
 const sheet=await load('source.png');
 if(sheet.width!==1274||sheet.height!==800)throw Error('Expected 1274x800 sheet');
 const frames=[...new Map(clips.flatMap(c=>c.frames).filter(f=>f.pixelSize[0]>1).map(f=>[f.sprite,f])).values()];
 const canvas=document.createElement('canvas');canvas.width=2016;canvas.height=2048;
 const g=canvas.getContext('2d');g.imageSmoothingQuality='high';
 const tile=document.createElement('canvas'),ctx=tile.getContext('2d');
 function bounds(data,w,h,threshold){
   let l=w,r=0,t=h,b=0;
   for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(data[(y*w+x)*4+3]>threshold){
     l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);b=Math.max(b,y)
   }
   if(r<=l||b<=t)throw Error('empty slot');
   return [l,t,r-l+1,b-t+1]
 }
 const originals=await Promise.all(frames.map(f=>load('../../../art/original-vfx/'+f.file)));
 frames.forEach((f,i)=>{
   const col=i%7,row=Math.floor(i/7),x=[69,242,414,586,758,930,1103][col]+4,y=[35,227,418,610][row]+4;
   const w=163,h=166;
   tile.width=w;tile.height=h;
   ctx.drawImage(sheet,x,y,w,h,0,0,w,h);
   const rgba=ctx.getImageData(0,0,w,h),a=rgba.data;
   // Estimate the background independently per panel. Use both dark and bright
   // deviations so the navy shadow and the deep red dry-brush strokes survive.
   let bg=[0,1,2].map(j=>{
     let vals=[];
     for(let k=j;k<a.length;k+=4)vals.push(a[k]);
     return vals.sort((a,b)=>a-b)[Math.floor(vals.length/2)]
   });
   for(let k=0;k<a.length;k+=4){
     const dif=bg.map((c,j)=>a[k+j]-c);
     let minAlpha=Math.max(...dif.map((v,j)=>v<0?-v/bg[j]:v/(255-bg[j])));
     let strength=Math.max(...dif.map(Math.abs));
     let alpha=Math.min(1,Math.max(0,(strength-5)/13))*Math.min(1,Math.max(minAlpha,Math.pow(minAlpha,.64)*1.18));
     if(alpha<.04){a[k+3]=0;continue}
     for(let j=0;j<3;j++)a[k+j]=bg[j]+dif[j]/alpha;
     a[k+3]=255*alpha;
   }
   const [sx,sy,sw,sh]=bounds(a,w,h,70);
   const ref=originals[i];
   tile.width=ref.width;tile.height=ref.height;ctx.drawImage(ref,0,0);
   let [rx,ry,rw,rh]=bounds(ctx.getImageData(0,0,ref.width,ref.height).data,ref.width,ref.height,45);
   const [l,low,right,top]=f.worldBounds;
   const scaleX=rw/sw,scaleY=rh/sh;
   tile.width=w;tile.height=h;ctx.putImageData(rgba,0,0);
   for(let extra of [0,1024]){
     const dx=col*288+184+Math.round(l*64)+rx-sx*scaleX;
     const dy=row*256+128-Math.round(top*64)+ry-sy*scaleY+extra;
     g.save();g.beginPath();g.rect(col*288+2,row*256+2+extra,284,252);g.clip();
     g.drawImage(tile,dx,dy,w*scaleX,h*scaleY);g.restore();
   }
 });
 document.body.textContent=canvas.toDataURL();
}
