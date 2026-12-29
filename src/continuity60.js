const load=(n,v)=>new Promise((ok,no)=>{let im=new Image;im.onload=()=>{let c=document.createElement('canvas');c.width=im.width;c.height=im.height;let g=c.getContext('2d',{willReadFrequently:true});g.drawImage(im,0,0);ok(g)};im.onerror=()=>no(Error(n));im.src='../../../dist/HazelKnight-1.0.0-test'+v+'/BepInEx/plugins/HazelKnight/'+n+'.png'});
let report=[];
function stats(a){
 let mass=0,area=0,bright=0;
 for(let k=3;k<a.length;k+=4){mass+=a[k]/255;area+=a[k]>=40;bright+=a[k]*a[k-2]/65025}
 return [area,Math.round(mass),Math.round(bright)]
}
async function atlas(clips,art){
 let name=art?'NailArts':'MintSlash',[old,out]=await Promise.all([load(name,58),load(name,59)]);
 let frames=[...new Map(clips.flatMap(c=>c.frames).filter(f=>f.pixelSize[0]>1).map(f=>[f.sprite,f])).values()];
 let prev;
 frames.forEach((f,i)=>{
 let [j,w,h,cols,y]=!art?[i,576,512,7,0]:i<6?[i,1024,640,2,0]:i<13?[i-6,1408,320,2,1920]:[i-13,1120,240,3,3200];
 let x=j%cols*w,top=y+Math.floor(j/cols)*h,im=out.getImageData(x,top,w,h),a=im.data,b=old.getImageData(x,top,w,h).data;
 let stage=art?j:[0,1,0,1,0,1,2][i%7],spin=art&&i>=13;
 let rec={key:f.sprite,old:stats(b),source:stats(a)};
 let center=art?(i<6?[611,326]:i<13?[812,165]:[560,120]):[[356,248],[340,300],[350,350],[350,155]][Math.floor(i/7)];
 recolor(a,b,w,h,...center,spin?.43:stage===0||art&&stage<3?.67:.34);
 if(!art&&stage>0)attach(a,prev,w,h,i===8?84:28,rec);
 if(art&&!spin&&j>=(i<6?2:1))attach(a,prev,w,h,24,rec);
  if(spin&&j<4){
  const delta=48000/rec.source[1];
  for(let k=3;k<a.length;k+=4)a[k]*=delta;
 }
 if(spin&&j===5)attach(a,prev,w,h,16,rec);
  rec.result=stats(a);
 if(rec.offset){
   let last=report[report.length-1].result;
   if(rec.result.some((s,k)=>s>=last[k]||s<1))throw Error('non-decaying '+f.sprite);
   for(let k=3;k<a.length;k+=4)if(a[k]>prev[k])throw Error('escape '+f.sprite)
 }
 report.push(rec);prev=a;out.putImageData(im,x,top)
 });return out.canvas.toDataURL().split(',')[1]
}
async function pack(basic,art){document.body.textContent=[await atlas(basic,false),await atlas(art,true),JSON.stringify(report)].join('|')}
// Map 58's paint inside the supplied silhouette using radial coordinates.
// Registration and opacity never come from the old stylized perimeter.
function recolor(a,b,w,h,cx,cy,amount){
 const N=1200,ang=Math.PI*2,ratio=w/h;
 function idx(x,y){return Math.floor((Math.atan2((y-cy)*ratio,x-cx)/ang+.5)*(N-1))}
 function rays(data){
  let lo=new Float32Array(N).fill(1e4),hi=new Float32Array(N);
  for(let y=0;y<h;y++)for(let x=0,k=y*w*4;x<w;x++,k+=4){
   if(data[k+3]<51)continue;
   let n=idx(x,y),r=Math.hypot(x-cx,(y-cy)*ratio);
   lo[n]=Math.min(lo[n],r);hi[n]=Math.max(hi[n],r)
  }
  return Array.from(lo,(v,i)=>{
   let L=0,R=0,S=0;
   for(let j=-6;j<=6;j++){let k=(i+j+N)%N;if(hi[k]){let t=7-Math.abs(j);L+=lo[k]*t;R+=hi[k]*t;S+=t}}
   return [L/S,R/S]
  })
 }
 let A=rays(a),B=rays(b);
 for(let y=0;y<h;y++)for(let x=0,k=y*w*4;x<w;x++,k+=4){
  if(!a[k+3])continue;
  let n=idx(x,y),[l,r]=A[n],[L,R]=B[n],d=Math.hypot(x-cx,(y-cy)*ratio);
  let t=(d-l)/(r-l),s=(L+t*(R-L))/d;
  if(!(t>0&&t<1&&R>L+3))continue;
  let X=Math.round(cx+(x-cx)*s),Y=Math.round(cy+(y-cy)*s);
  if(X<0||Y<0||X>=w||Y>=h)continue;
  let m=4*(Y*w+X),q=amount*Math.min(1,b[m+3]/160,t*9,(1-t)*9);
  for(let z=0;z<3;z++)a[k+z]+=q*(b[m+z]-a[k+z])
 }
}
// Register the tail against the painted arc in pivot space, retaining the original gaps.
function attach(a,p,w,h,limit,rec){
 let pts=[],best=-1,dx=0,dy=0;
 for(let y=2;y<h-2;y+=3)for(let x=2;x<w-2;x+=3){let k=(y*w+x)*4+3;if(a[k]>45)pts.push(k)}
 function score(x,y){
  let off=(x+y*w)*4,s=0;
  for(let k of pts)s+=a[k]*Math.min(155,p[k+off]||0);
  s*=1-.12*(x*x+y*y)/(limit*limit);
  if(s>best){dx=x;dy=y;best=s}
 }
 for(let y=-limit;y<=limit;y+=4)for(let x=-limit;x<=limit;x+=4)score(x,y);
 let u=dx,v=dy;
 for(let y=v-2;y<=v+2;y++)for(let x=u-2;x<=u+2;x++)score(x,y);
 let src=a.slice(),sum=0,hit=0;a.fill(0);
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  let k=(y*w+x)*4;if(!src[k+3])continue;
  if(x+dx<2||y+dy<2||x+dx>=w-2||y+dy>=h-2)continue;
  let m=k+4*(dx+dy*w);
  let alpha=src[k+3];sum+=alpha;if(p[m+3]>30)hit+=alpha;
  for(let j=0;j<3;j++)a[m+j]=src[k+j];
  a[m+3]=Math.min(alpha,p[m+3])
 }
 rec.offset=[dx,dy];rec.retained=Math.round(hit/sum*100)
}


