// Import the supplied, labelled 1518 x 640 sprite contact sheet. All boxes
// exclude text and use the native frame's world-space rectangle, not a centred pivot.
const boxes=[
 [217,38,429,162],[434,28,645,162],[652,17,862,162],
 [868,26,1080,162],[1081,27,1297,162],[1300,65,1517,162],
 [0,177,214,217],[216,177,432,217],[433,179,648,217],
 [649,197,864,217],[865,182,1081,217],[1082,195,1298,217],[1299,202,1517,217],
 [0,240,215,275],[216,236,432,275],[433,236,648,275],[649,236,864,275],
 [865,235,1081,275],[0,292,216,331]
];
async function pack(clips){
 const texture=new Image();
 await new Promise((resolve,reject)=>{texture.onload=resolve;texture.onerror=reject;texture.src='source.webp'});
 if(texture.width!==1518||texture.height!==640)throw Error('Unexpected sheet size');
 const tile=document.createElement('canvas'),atlas=document.createElement('canvas');
 atlas.width=1408;atlas.height=3360;
 const g=atlas.getContext('2d');g.imageSmoothingQuality='high';
 let frames=[...new Map(clips.flatMap(c=>c.frames).filter(f=>f.pixelSize[0]>1).map(f=>[f.sprite,f])).values()];
 if(frames.length!==boxes.length)throw Error('Incomplete frame list');
 frames.forEach((f,i)=>{
   let [x,y,r,b]=boxes[i],w=r-x,h=b-y;
   tile.width=w;tile.height=h;
   const ctx=tile.getContext('2d');
   ctx.drawImage(texture,x,y,w,h,0,0,w,h);
   const rgba=ctx.getImageData(0,0,w,h),a=rgba.data;
   // Recover a straight-alpha sprite from a dark, lossy matte.
   let pixels=0;
   for(let p=0;p<a.length;p+=4){
     let level=Math.max(a[p]-26,a[p+1]-34,a[p+2]-45);
     if(level<=12){a[p+3]=0;continue}
     let alpha=Math.min(1,Math.max(level/210,Math.pow((level-12)/150,.74)));
     for(let j=0;j<3;j++){
       let matte=[26,34,45][j];
       a[p+j]=matte+(a[p+j]-matte)/alpha;
     }
     a[p+3]=255*alpha;if(alpha>.1)pixels++;
   }
   if(pixels<15)throw Error('Missing ink '+f.sprite);
   ctx.putImageData(rgba,0,0);
   const [l,low,right,top]=f.worldBounds;
   g.drawImage(tile,i%2*704+352+Math.round(64*l),Math.floor(i/2)*336+168-Math.round(64*top),
     Math.round(64*(right-l)),Math.round(64*(top-low)));
 });
 document.body.textContent=atlas.toDataURL();
}

