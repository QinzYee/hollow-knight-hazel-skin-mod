const load=path=>new Promise((ok,no)=>{let im=new Image();im.onload=()=>ok(im);im.onerror=()=>no(Error(path));im.src=path});
function canvas(w,h){let c=document.createElement('canvas');c.width=w;c.height=h;return c.getContext('2d',{willReadFrequently:true})}
function box(g,threshold){
 let w=g.canvas.width,h=g.canvas.height,a=g.getImageData(0,0,w,h).data,l=w,r=0,t=h,b=0;
 for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(a[(y*w+x)*4+3]>threshold){l=Math.min(x,l);r=Math.max(x,r);t=Math.min(t,y);b=Math.max(b,y)}
 if(l>=r||t>=b)throw Error('empty');
 return [l,t,r-l+1,b-t+1]
}
async function pack(rows){
 const old=await load('../../../dist/HazelKnight-1.0.0-test88/BepInEx/plugins/HazelKnight/MintSlash.png');
 let atlas=canvas(4032,2048),guide=canvas(4032,2048),proof=canvas(1344,864),all=canvas(1260,640),checks=[];
 for(let i=0;i<28;i++){
  let f=rows[i],m=await load('../../../art/original-vfx/'+f.file),[left,bot,right,top]=f.worldBounds.split(' ').map(Number),row=Math.floor(i/7),col=i%7,X=col*576,Y=row*512;
  let g=canvas(576,512),ink=canvas(576,512),base=canvas(576,512);
  g.drawImage(m,Math.round(368+128*left),Math.round(256-128*top),m.width*2,m.height*2);
  guide.drawImage(g.canvas,X,Y);
// Atlas transfer only: the existing texture supplies the colour channels and
// the source clip supplies the entire opacity channel, including fine gaps.
  base.drawImage(old,X,Y,576,512,0,0,576,512);
  let dest=box(g,14),crop=box(base,12);
  const mask=g.getImageData(0,0,576,512),src=base.getImageData(0,0,576,512).data;
  const pixels=mask.data;
  const arc=col===0||col===2||col===4;
  const horiz=row<2;
  function coords(x,y,b){
    let u=(x-b[0])/b[2],v=(y-b[1])/b[3];
    if(!arc)return horiz?[u,v]:[v,u];
    let a=horiz?1.04-u:row===2?1.04-v:v+.04;
    let c=(horiz?v:u)-.5;
    return [.5+Math.atan2(c,a)/Math.PI,Math.hypot(a,c)]
  }
  function ranges(a,b,limit){
    let lo=new Float64Array(321).fill(5),hi=new Float64Array(321).fill(-5);
    for(let y=b[1];y<b[1]+b[3];y++)for(let x=b[0];x<b[0]+b[2];x++){
      if(a[4*(576*y+x)+3]<limit)continue;
      let [t,r]=coords(x,y,b),i=Math.round(t*320);
      lo[i]=Math.min(lo[i],r);hi[i]=Math.max(hi[i],r)
    }
    const smooth=arr=>Array.from(arr,(_,i)=>{
      let total=0,w=0;
      for(let j=0;j<=320;j++)if(lo[j]<=hi[j]){
        let k=Math.exp(-((j-i)**2)/125);total+=k*arr[j];w+=k
      }
      return total/w
    });
    return [smooth(lo),smooth(hi)]
  }
  let target=ranges(pixels,dest,54),source=ranges(src,crop,75);
  const clamp=v=>Math.min(1,Math.max(0,v));
  function lerp(a,t){let i=Math.min(319,Math.floor(t));return a[i]+(a[i+1]-a[i])*(t-i)}
  for(let y=0;y<512;y++)for(let x=0;x<576;x++){
    let idx=4*(y*576+x);if(!pixels[idx+3])continue;
    let [t,r]=coords(x,y,dest);t=clamp(t)*320;
    let lo=lerp(target[0],t),hi=lerp(target[1],t),v=clamp((r-lo)/Math.max(.001,hi-lo));
    let a=lerp(source[0],t),b=lerp(source[1],t),q=a+v*(b-a);
    let angle=(t/320-.5)*Math.PI;
    let U=arc?(horiz?1.04-q*Math.cos(angle):.5+q*Math.sin(angle)):horiz?t/320:q;
    let V=arc?(horiz?.5+q*Math.sin(angle):row===2?1.04-q*Math.cos(angle):q*Math.cos(angle)-.04):horiz?q:t/320;
        let mix=arc?.94:.93;
    if(row===1&&arc)mix=.06;
    if(col>=5)mix=.61;
    let xx=crop[0]+(x-dest[0])*(1-mix)*crop[2]/dest[2]+mix*U*crop[2],yy=crop[1]+(y-dest[1])*(1-mix)*crop[3]/dest[3]+mix*V*crop[3];
    let x0=Math.floor(xx),y0=Math.floor(yy),dx=xx-x0,dy=yy-y0;
    let rgb=[0,0,0],sum=0;
    for(let j=0;j<2;j++)for(let k=0;k<2;k++){
      let p=4*((y0+j)*576+x0+k),w=(j?dy:1-dy)*(k?dx:1-dx)*src[p+3];
      for(let c=0;c<3;c++)rgb[c]+=w*src[p+c];
      sum+=w;
    }
    if(sum>42){for(let c=0;c<3;c++)pixels[idx+c]=rgb[c]/sum;continue}
    let best=-1,score=Infinity;
    for(let radius=0;radius<580;radius++){
      let cx=Math.round(xx),cy=Math.round(yy);
      for(let j=-radius;j<=radius;j++)for(let k of [-radius,radius]){
        for(let off of [j*576+k,k*576+j]){
          let p=4*(cy*576+cx+off);
          if(src[p+3]>=64&&j*j+radius*radius<score){score=j*j+radius*radius;best=p}
        }
      }
      if(best>=0)break;
    }
    if(best<0)throw Error('Missing source colour');
    pixels[idx]=src[best];pixels[idx+1]=src[best+1];pixels[idx+2]=src[best+2];
  }
  g.putImageData(mask,0,0);
  const original=guide.getImageData(X,Y,576,512).data,final=g.getImageData(0,0,576,512).data;
  for(let k=3;k<original.length;k+=4)if(original[k]!==final[k])throw Error('Alpha mismatch '+i);
  atlas.drawImage(g.canvas,X,Y);
  checks.push([f.sprite,dest,crop]);
 }
 for(let [p,w,h] of [[proof,1344,864],[all,1260,640]]){p.fillStyle='#182238';p.fillRect(0,0,w,h)}
 for(let j=0;j<4;j++)for(let i=0;i<2;i++){
   [guide.canvas,old,atlas.canvas].forEach((im,k)=>proof.drawImage(im,i*576,j*512,576,512,k*448+i*224,j*216,224,200))
 }
 all.drawImage(atlas.canvas,0,0,1260,640);
 document.body.textContent=[atlas,proof,all].map(g=>g.canvas.toDataURL().split(',')[1]).concat(JSON.stringify(checks)).join('|')
}





