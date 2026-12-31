function contrast(g,strength,fade,red){
 const im=g.getImageData(0,0,g.canvas.width,g.canvas.height),p=im.data;
 const s=strength*(fade?.54:1)*(red?.58:1);
 for(let i=0;i<p.length;i+=4){
  if(!p[i+3])continue;
  let r=p[i],v=p[i+1],b=p[i+2],y=.213*r+.715*v+.072*b;
  let mint=!red&&v>r+18&&v>b+3;
  let gain=1+s*(mint?.20:.15*Math.max(-1,Math.min(1,(y-164)/43)));
  for(let k=i;k<i+3;k++)p[k]=(p[k]+(mint?.10*s*(p[k]-y):0))*gain;
  p[i+3]=Math.min(255,p[i+3]*(1+.1*s))
 }
 g.putImageData(im,0,0)
}
async function release(){
 const image=new Image();
 image.onload=()=>{
  if(image.width!==4032||image.height!==2048)throw Error('Invalid atlas');
  const atlas=document.createElement('canvas'),cell=document.createElement('canvas');
  atlas.width=4032;atlas.height=2048;cell.width=576;cell.height=512;
  const ctx=atlas.getContext('2d'),g=cell.getContext('2d',{willReadFrequently:true});
  for(let i=0;i<28;i++){
   const col=i%7,x=col*576,y=Math.floor(i/7)*512;
   g.clearRect(0,0,576,512);
   g.drawImage(image,x,y,576,512,0,0,576,512);
   const before=g.getImageData(0,0,576,512).data;
   contrast(g,1,col!==0&&col!==2&&col!==4,col>=4);
   const after=g.getImageData(0,0,576,512).data;
   let changed=0;
   for(let j=0;j<before.length;j+=4){
    if(Boolean(before[j+3])!==Boolean(after[j+3]))throw Error('Outline changed: '+i);
    if(before[j]!==after[j])changed++;
   }
   if(!changed)throw Error('Empty frame: '+i);
   ctx.drawImage(cell,x,y);
  }
  document.body.textContent=atlas.toDataURL().split(',')[1];
 };
 image.src='../slash-90/MintSlash.png';
}
release();
