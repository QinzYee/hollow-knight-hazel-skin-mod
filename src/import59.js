const load=src=>new Promise((ok,bad)=>{let im=new Image;im.onload=()=>ok(im);im.onerror=()=>bad(Error(src));im.src=src});
function canvas(w,h){let c=document.createElement('canvas');c.width=w;c.height=h;return c}
function extent(d,w,h,t){
 let l=w,r=-1,u=h,b=-1;
 for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(d[4*(y*w+x)+3]>t){
 l=Math.min(l,x);u=Math.min(u,y);r=Math.max(r,x);b=Math.max(b,y)}
 if(l>=r||u>=b)throw Error('Missing frame');return [l,u,r-l+1,b-u+1]
}
function cut(sheet,i,art){
 let col=i%7,row=Math.floor(i/7);
 let [x,y,r,b]=art?boxes[i]:[[73,246,418,590,762,934,1107][col],[39,231,422,614][row]];
 let w=art?r-x:163,h=art?b-y:166;
 let ctx=canvas(w,h).getContext('2d');ctx.drawImage(sheet,x,y,w,h,0,0,w,h);
 let a=ctx.getImageData(0,0,w,h).data;
 let bg=art?[26,34,45]:[0,1,2].map(j=>{let v=[];for(let k=j;k<a.length;k+=4)v.push(a[k]);return v.sort((a,b)=>a-b)[v.length>>1]});
 for(let k=0;k<a.length;k+=4){
  let dif=bg.map((c,j)=>a[k+j]-c),level=Math.max(...dif);
  let m=Math.max(...dif.map((v,j)=>v<0?-v/bg[j]:v/(255-bg[j])));
  let alpha=art?(level<=12?0:Math.min(1,Math.max(level/210,((level-12)/150)**.74))):
    Math.min(1,Math.max(0,(Math.max(...dif.map(Math.abs))-5)/13))*Math.min(1,Math.max(m,m**.64*1.18));
  if(alpha<.04)alpha=0;
  for(let j=0;j<3;j++)a[k+j]=alpha*bg[j]+(alpha?dif[j]:0);
  a[k+3]=255*alpha
 }
 return {a,w,h}
}
// Inverse sampling in premultiplied RGBA. Limit overshoot at transparent edges.
function weights(t){
 let q=t*t,p=q*t;
 return [(-t+2*q-p)*.5,1-2.5*q+1.5*p,(t+4*q-3*p)*.5,(p-q)*.5]
}
function render(ctx,tile,source,target,slot,key){
 let {a,w,h}=tile,[sx,sy,sw,sh]=source,[tx,ty,tw,th]=target,[X,Y,W,H]=slot;
 let u=tw/sw,v=th/sh,dx=tx-u*sx,dy=ty-v*sy;
 let out=ctx.createImageData(W,H),d=out.data,count=0;
 const clamp=(x,l,h)=>Math.max(l,Math.min(h,x));
 for(let y=0;y<H;y++){
 let fy=(y+.5-dy)/v-.5,j=Math.floor(fy);if(j< -1||j>=h)continue;
 let wy=weights(fy-j);
 for(let x=0;x<W;x++){
 let fx=(x+.5-dx)/u-.5,i=Math.floor(fx);if(i< -1||i>=w)continue;
 let wx=weights(fx-i),s=[0,0,0,0],avg=[0,0,0,0];
 for(let l=0;l<4;l++)for(let m=0;m<4;m++){
 let k=4*(clamp(j+l-1,0,h-1)*w+clamp(i+m-1,0,w-1)),p=wy[l]*wx[m];
 for(let z=0;z<4;z++){s[z]+=a[k+z]*p;avg[z]+=a[k+z]*[1,3,3,1][m]*[1,3,3,1][l]/64}
 }
 let A=clamp(s[3]+.84*(s[3]-avg[3]),0,255);
 if(A<5||s[3]<4)continue;
 let k=4*(y*W+x);
 for(let z=0;z<3;z++){
 let c=255*s[z]/s[3],blur=255*avg[z]/Math.max(1,avg[3]);
 d[k+z]=c+clamp((c-blur)*.89,-23,23)
 }
 d[k+3]=A;count++;
 }}
 if(count<30)throw Error(key);
 refine(d,W,H,W>576?12:3);let [x,y,r,b]=extent(d,W,H,50);
 if(x<1||y<1||x+r>=W||y+b>=H)throw Error('clipped '+key);
 ctx.putImageData(out,X,Y)
}
async function atlas(clips,art){
 let sheet=await load(art?'../arts-55/source.webp':'../slash-56/source.png');
 let frames=[...new Map(clips.flatMap(c=>c.frames).filter(f=>f.pixelSize[0]>1).map(f=>[f.sprite,f])).values()];
 let out=art?canvas(3360,3680):canvas(4032,2048),ctx=out.getContext('2d');
 let refs=await Promise.all(frames.map(f=>load('../../../art/original-vfx/'+f.file)));
 frames.forEach((f,i)=>{
 let tile=cut(sheet,i,art),[l,low,r,t]=f.worldBounds;
 let [j,w,h,cols,y]=!art?[i,576,512,7,0]:i<6?[i,1024,640,2,0]:i<13?[i-6,1408,320,2,1920]:[i-13,1120,240,3,3200];
 let slot=[j%cols*w,y+Math.floor(j/cols)*h,w,h];
 let src=[0,0,tile.w,tile.h],dst=[w/2+l*128,h/2-t*128,(r-l)*128,(t-low)*128];
 if(!art){
 let im=refs[i],c=canvas(im.width,im.height).getContext('2d');c.drawImage(im,0,0);
 let [x,y,r,b]=extent(c.getImageData(0,0,im.width,im.height).data,im.width,im.height,45);
 src=extent(tile.a,tile.w,tile.h,70);dst=[368+l*128+x*2+([15,17].includes(i)?5:0),256-t*128+y*2-([1,3].includes(i)?5:0),r*2,b*2];
 }
 render(ctx,tile,src,dst,slot,f.sprite)
 });return out.toDataURL().split(',')[1]
}
async function pack(basic,art){document.body.textContent=(await atlas(basic,false))+'|'+(await atlas(art,true))}
// Follow local edges in the enlarged raster. Diffuse along the stroke, not across it.
function refine(data,w,h,radius){
 const len=w*h,src=new Float32Array(len*4),tmp=new Float32Array(len*4);
 let minX=w,minY=h,maxX=0,maxY=0;
 for(let i=0;i<len;i++){
  let k=4*i,a=data[k+3]/255;
  if(a){let x=i%w,y=Math.floor(i/w);minX=Math.min(minX,x);maxX=Math.max(maxX,x);minY=Math.min(minY,y);maxY=Math.max(maxY,y)}
  for(let z=0;z<3;z++)src[k+z]=data[k+z]*a;
  src[k+3]=data[k+3]
 }
 let l=Math.max(1,minX-5),r=Math.min(w-2,maxX+5),t=Math.max(1,minY-5),b=Math.min(h-2,maxY+5);
 let u=src,v=tmp;
 const light=new Float32Array(len);
 for(let pass=0;pass<radius;pass++){
  for(let i=0;i<len;i++)light[i]=u[i*4+1]*.68+u[i*4+3]*.32;
  for(let y=t;y<=b;y++)for(let x=l;x<=r;x++){
   const i=y*w+x,k=i*4;
   if(!light[i]&&!light[i-1]&&!light[i+1]&&!light[i-w]&&!light[i+w]){v[k]=v[k+1]=v[k+2]=v[k+3]=0;continue}
   let dx=light[i+1]-light[i-1],dy=light[i+w]-light[i-w];
   let a=dx*dx,c=dy*dy,s=a+c+90;
   let q=.19*(c+45)/s,p=.19*(a+45)/s,m=-.095*dx*dy/s;
   for(let z=k;z<k+4;z++){
    let center=u[z];
    v[z]=Math.max(0,Math.min(255,center+q*(u[z-4]+u[z+4]-2*center)+p*(u[z-4*w]+u[z+4*w]-2*center)+m*(u[z+4*w+4]-u[z+4*w-4]-u[z-4*w+4]+u[z-4*w-4])))
   }
  }
  let swap=u;u=v;v=swap
 }
 for(let k=0;k<len*4;k+=4){
      if(w>576 && u[k+3]>9 && k>=12*w+12 && k<4*len-12*w-12){
    let i=k/4,avg=(light[i-3]+light[i+3]+light[i-3*w]+light[i+3*w])*.25;
    let delta=Math.max(-24,Math.min(24,(light[i]-avg)*.94));
    let factor=Math.max(.55,Math.min(1.48,1+delta/Math.max(30,light[i])));
    for(let j=0;j<4;j++)u[k+j]=Math.min(255,u[k+j]*factor);
   }
   let a=u[k+3];data[k+3]=a<6?0:a;
   for(let j=0;j<3;j++)data[k+j]=a<6?0:255*u[k+j]/a
 }
}


