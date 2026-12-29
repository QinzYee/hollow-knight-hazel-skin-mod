const source=[[185,70,420,314],[22,350,430,601],[12,636,583,884],[5,908,587,1173],[970,70,1246,314],[595,350,1246,601],[600,636,1246,884],[606,908,1246,1173]];
const specs=[
 [109,3.5,3,154,299,409,100],
 [97,8.5,5,439,584,413,114],
 [95,5.5,6,722,868,564,113],
 [94,3,4,1004,1152,576,112],
 [86,0,10.2,150,304,1227,112],
 [69,-.6,5.8,437,587,1231,115],
 [74,-.6,6.4,723,875,1232,119],
 [68,-.6,5.1,1008,1155,1232,118]
 ];
async function pack(clips,trail){
 const atlas=new Image();await new Promise((ok,fail)=>{atlas.onload=ok;atlas.onerror=fail;atlas.src='bolt-short.png'});
 const sheet=document.createElement('canvas');sheet.width=1800;sheet.height=400;
 const out=sheet.getContext('2d');
 let i=0;
 for(const [k,clip] of clips.entries())for(const [n,f] of clip.frames.entries()){
 const r=k?[0,1,1,2,2,3][n]:n;
 let [l,t,end,b]=source[k*4+r],cv=document.createElement('canvas');cv.width=end-l;cv.height=b-t;let ctx=cv.getContext('2d');ctx.drawImage(atlas,l,t,end-l,b-t,0,0,end-l,b-t);
 let a=ctx.getImageData(0,0,end-l,b-t).data,x0=cv.width,x1=0,y0=cv.height,y1=0;
 for(let y=0;y<cv.height;y++)for(let x=0;x<cv.width;x++)if(a[(y*cv.width+x)*4+3]>35){x0=Math.min(x0,x);y0=Math.min(y0,y);x1=Math.max(x1,x);y1=Math.max(y1,y)}

 const rect=[l+x0,t+y0,x1-x0+1,y1-y0+1];
 let [h,mid,inset,cap,base,nose,headWidth]=specs[k*4+r];
 if(k&&n===1){h=68;mid=1;inset=6;headWidth=114}
 if(k&&n===3){h=72;mid=-1;inset=6;headWidth=117}
 const ox=180,oy=112,right=f.worldBounds[2],left=f.worldBounds[0];
 const frame=document.createElement('canvas');frame.width=360;frame.height=200;
 const g=frame.getContext('2d');
 const scale=h/(base-cap), front=ox+right*64-inset, center=oy+mid;
 const topY=center-h/2+(rect[1]-cap)*scale;
 const split=r===0?rect[0]:nose-(k?211:192);
 let sh=rect[3]*scale, rear=front-headWidth, tip=ox+left*64+2;

 // Vary only the trailing ribbons on the two intermediate frames.
 if(r>0&&!trail){
   const bend=k&&n===1?10:k&&n===3?-11:0;
   const start=Math.round(tip), seam=Math.round(rear);
   for(let x=start;x<seam;x++){
     let u=(x-start)/(seam-start);
     g.save();if(bend){g.beginPath();g.rect(x,0,1,200);g.clip()}
     g.drawImage(atlas,rect[0],rect[1],split-rect[0],rect[3],start,topY+bend*Math.sin(Math.PI*u)*(1-u),seam-start,sh);
     g.restore();if(!bend)break;

   }

 }
 const head=frame.getContext('2d');
 head.drawImage(atlas,split,rect[1],nose-split,rect[3],r?Math.round(rear):rear,topY,front-(r?Math.round(rear):rear),sh);
 if(r>0&&trail)trail(g,Math.round(rear),Math.round(tip),k,n);
 let pixels=g.getImageData(0,0,360,200).data,red=0,maxX=0;
 for(let p=0;p<pixels.length;p+=4)if(pixels[p+3]>30){
  let x=p/4%360,y=Math.floor(p/1440);
  if(x<2||x>357||y<2||y>197)throw Error('clip '+f.sprite);
  if(pixels[p]>120&&pixels[p]>pixels[p+1]*1.6)red++;
  maxX=Math.max(x,maxX)
 }
 if(red<15||Math.abs(maxX-front)>4)throw Error(f.sprite+' '+red+' '+maxX+' '+front);
 out.drawImage(frame,i%5*360,Math.floor(i/5)*200);i++;
 }
 if(i!==10)throw Error(i);
 document.body.textContent=sheet.toDataURL();
}

