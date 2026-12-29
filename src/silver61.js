// Outer and inner cubics share tips. Coordinates in the peak frame, independent of tail crop.
const curves=[
 [[99,2,55,7,3,28,3,55,3,80,36,92,77,96],[99,2,74,10,33,31,34,56,35,73,53,85,77,96]],
 [[69,96,29,94,3,77,3,51,3,10,58,-16,98,29],[69,96,50,85,36,72,36,60,36,38,67,31,98,29]],
 [[2,97,7,47,24,3,52,3,81,3,96,45,97,98],[2,97,16,67,33,34,52,34,72,34,86,62,97,98]],
 [[3,9,4,56,18,97,54,97,84,97,102,49,88,2],[3,9,15,44,29,67,51,67,72,67,87,41,88,2]],
 [[87,2,43,8,3,40,3,78,3,109,45,101,98,60],[87,2,56,18,33,43,33,64,33,84,62,78,98,60]],
 [[99,4,51,2,1,17,1,49,1,81,46,99,98,90],[99,4,67,9,32,23,32,49,32,72,63,84,98,90]]
];
const silver=['#394d60','#586c7c','#778b99','#9eafbc','#bdcbd2','#d1dbe0','#f3f6f6','#94dbcb'];
const red=['#601729','#842135','#a82b37','#cd3840','#e95151','#fa7971','#ffb8ae','#ff9388'];
function point(c,t){
 let k=t<.5?0:6,u=t*2-k/6,v=1-u;
 return [0,1].map(j=>c[k+j]*v**3+3*c[k+j+2]*u*v*v+3*c[k+j+4]*u*u*v+c[k+j+6]*u**3)
}
function brush(g,at,palette){
 return (a,b,l,r,c,alpha=1,bias=0,tip=.72)=>{
 let path=new Path2D(),steps=Math.max(32,Math.ceil((b-a)*240));
 for(let side of [-1,1])for(let i=0;i<=steps;i++){
 let u=side<0?i/steps:1-i/steps,t=a+(b-a)*u;
 let v=(l+r)/2+(r-l)*side*.5*Math.sin(Math.PI*u)**tip+bias*(u-.5);
 path.lineTo(...at(t,v))
 }
 g.fillStyle=palette[c];g.globalAlpha=alpha;g.fill(path);g.globalAlpha=1
 }
}
function draw(g,d,mode,n){
 let [o,h]=curves[d],rage=mode===2,split=mode===1;
 let at=(t,s)=>{let A=point(o,t),B=point(h,t);return A.map((v,j)=>v+s*(B[j]-v))};
 let stroke=brush(g,at,rage?red:silver);
 if(d<4&&n){
  const [start,end]=[[.49,.99],[.675,.994],[.618,.995],[.64,.99]][d];
  let a=start-(rage?.16:0),b=end;
  if(n===2){
   for(let i=0;i<5;i++)stroke(.55+i*.048,.78+i*.044,.13+i*.092,.19+i*.092,i%2?3:4,.76,-.1);
   return
  }
  stroke(a,b,.02,rage?.8:.53,1,.84,.12);
  stroke(a+.026,b-.02,.08,.4,3,.99,.13);
  stroke(a+.084,b-.014,.09,.29,4,1,.08);
  stroke(a+.14,b-.05,.12,.19,6,.93,.08);
  stroke(a+.055,b-.09,.32,.38,7,.88,.11);
  stroke(a+.092,b-.013,.47,.52,2,.9,-.04);
  if(rage)stroke(.46,.96,.38,.7,4,.94,.09);
  return
 }
 let k=d===4?n-1:d===5?(n===2?1.5:n>2?n-1:n):0;
 if(k>=2){
  let s=k-2;
  for(let i=0;i<6;i++){
   let a=.02+i*.041+s*.034,b=(d===4?.63:.51)-i*.026-s*.047;
   if(b>a)stroke(a,b,.045+i*.128,.045+i*.128+[.139,.12,.076,.074,.05,.04][i]/(1+s*.59),[4,5,3,7,3,2][i],.98-.149*s,-.042)
  }
  if(d===4)for(let i=0;i<4;i++)stroke(.5+i*.045+s*.035,.87-i*.032-s*.046,.06+i*.155,.06+i*.155+.078/(1+s),i===1?5:3,.92-.29*s,.04);
  return
 }
 // First great slash opens into the full swing. Shorten strokes on the same rails.
 let lo=k<0?.125:k===1?.014:0,hi=k===1.5?.792:k===1?.91:1,size=k===1.5?.595:k===1?.78:k<0?.9:1;
 function p(a,b,l,r,c,alpha=1,drift=0,t=.72){
  stroke(lo+a*(hi-lo),lo+b*(hi-lo),l*size,r*size,c,alpha,drift*size,t)
 }
 p(0,1,0,1,0,.79,0,.13);
 p(.008,.983,.01,.86,2,.96,.02,.38);
 p(.04,.94,.012,.58,3,1,.04,.56);
 p(.135,.92,.006,.37,4,1,.006);
 p(.26,.82,.017,.202,5,1,-.034);
 p(.32,.66,.025,.091,6,.99,-.05);
 p(.08,.54,.135,.181,6,.93,-.135);
 p(.44,.92,.25,.32,5,.97,-.16);
 p(.115,.71,.31,.405,2,.85,-.23);
 p(.21,.82,.45,.568,1,.85,.19);
 p(.29,.796,.525,.612,7,.98,-.135);
 p(.43,.69,.552,.58,5,.98,-.09);
 p(.13,.47,.62,.75,3,.94,-.23);
 p(.39,.89,.66,.76,3,.78,.26);
 p(.535,.955,.77,.836,1,.94,-.18);
 p(.25,.65,.854,.908,2,.81,-.12);
 p(.62,.954,.065,.12,4,.91,.106);
 p(.09,.322,.263,.314,4,.83,.16);
 if(d<4){
  // Separate dry-brush ends along the sweep rather than rounding the tips together.
  p(.035,.4,.71,.94,1,.88,-.24);
  p(.052,.27,.17,.28,4,.96,.23);
  p(.09,.36,.51,.63,3,.95,-.32);
  p(.63,.95,.48,.63,2,.97,.26);
  p(.69,.98,.3,.4,3,.89,-.22);
  p(.53,.89,.87,.97,1,.93,.12)
 }
 if(split){p(.11,.86,.34,.46,1,.97,.12);p(.22,.81,.69,.746,7,.92,-.14)}
 if(rage){p(.05,.39,.65,1.11,3,.9,-.29);p(.53,.945,.48,.86,3,.87,.36)}
 for(let i=0;i<6;i++)p(.019+i*.068,.21+i*.086,.105+i*.118,.13+i*.118,i%2?4:2,.9,-.15)
}
function spin(g,n){
 let phase=Math.PI+(n===5?4:n)*Math.PI*2/5;
 for(let i=0;i<2;i++){
 let angle=phase+Math.PI*i;
 let at=(t,v)=>{
 let a=angle+(t-.5)*2.96,r=1-.398*v;
 return [50+49*r*Math.cos(a),50+47*r*Math.sin(a)]
 };
 let paint=brush(g,at,silver),q=i?.62:1;
 if(n===5){
 paint(.12,.84,.12,.69,2,.42);paint(.27,.76,.2,.4,4,.57);continue
 }
 paint(0,1,0,1,0,.81,0,.18);
 paint(.012,.983,.03,.85,2,.8*q,.06,.34);
 paint(.09,.96,.12,.68,3,.95*q,-.13);
 paint(.21,.92,.16,.51,4,.98*q,.05);
 paint(.39,.91,.21,.37,5,q,.095);
 paint(.44,.82,.2,.27,6,q,.05);
 paint(.18,.64,.46,.55,1,.8,-.17);
 paint(.18,.72,.615,.692,7,.68*q,-.1);
 paint(.54,.97,.66,.81,2,.95,.11);
 paint(.07,.44,.09,.155,4,q,.1);
 paint(.13,.33,.69,.83,3,q,-.14)
 }
}
const report=[];
function atlas(clips,art){
 let canvas=document.createElement('canvas');canvas.width=art?3360:4032;canvas.height=art?3680:2048;
 let g=canvas.getContext('2d',{willReadFrequently:true});
 let frames=[...new Map(clips.flatMap(c=>c.frames).filter(f=>f.pixelSize[0]>1).map(f=>[f.sprite,f])).values()];
 let prev;
 frames.forEach((f,i)=>{
 let [j,w,h,cols,y]=!art?[i,576,512,7,0]:i<6?[i,1024,640,2,0]:i<13?[i-6,1408,320,2,1920]:[i-13,1120,240,3,3200];
 let x=j%cols*w,top=y+Math.floor(j/cols)*h;
 let n=art?j:[0,1,0,1,0,1,2][j%7],d=art?i<6?4:i<13?5:6:Math.floor(i/7);
 let [l,b,r,t]=frames[art?[1,6,15][d-4]:i-n].worldBounds;
 g.save();g.translate(x+(art?w/2:368)+128*l,top+h/2-128*t);g.scale((r-l)*1.28,(t-b)*1.28);
 if(d===6)spin(g,n);else draw(g,d,art?0:Math.min(2,Math.floor(j%7/2)),n);
 g.restore();
 let im=g.getImageData(x,top,w,h),a=im.data;
 let decay=n>(d===4?1:d===6?4:0),area=0,mass=0,bright=0,white=0,kept=0,total=0;
 for(let k=3;k<a.length;k+=4){
  if(!a[k])continue;
  total+=a[k];
  if(decay)a[k]=Math.min(a[k],prev[k]);
  kept+=a[k];
  let u=(k>>2)%w,v=Math.floor(k/4/w);
  if(a[k]>12&&(u<2||v<2||u>=w-2||v>=h-2))throw Error('clipping '+f.sprite);
  area+=a[k]>=40;mass+=a[k]/255;bright+=a[k]*a[k-2]/65025;white+=a[k]>160&&a[k-3]>230
 }
 let metrics=[area,Math.round(mass),Math.round(bright)];
 if(area<30||decay&&metrics.some((v,j)=>v>=report.at(-1).metrics[j]))throw Error('area '+f.sprite+' '+metrics);
 report.push({key:f.sprite,metrics,white,decay,kept:Math.round(100*kept/total)});
 prev=a;g.putImageData(im,x,top)
 });return canvas.toDataURL().split(',')[1]
}
async function pack(basic,art){document.body.textContent=[atlas(basic,false),atlas(art,true),JSON.stringify(report)].join('|')}



