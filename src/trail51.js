// Horizontal wake, with separate shear layers travelling along the projectile axis.
function wake(g,seam,tip,shade,n){
 const rim=g.getImageData(seam,0,6,200).data;
 const ys=Array.from({length:200},(_,i)=>i).filter(y=>rim[y*24+3]>110);
 const top=ys[0],bottom=ys.at(-1),span=bottom-top,length=seam-tip;
 const img=g.createImageData(seam,200),a=img.data;
 const clamp=v=>Math.min(1,Math.max(0,v));
 const peaks=shade?[[.16,.68,.11],[.33,1,.13],[.52,.46,.12],[.68,.88,.125],[.84,.58,.08]]:
 [[.12,.51,.1],[.265,.78,.14],[.46,1,.22],[.64,.83,.11],[.8,.67,.1],[.91,.32,.055]];
 for(let y=top-2;y<=bottom+2;y++){
   let v=(y-top)/span,depth=0;
   for(const [i,[p,h,w]] of peaks.entries()){
     let z=(v-p)/w;
     depth=Math.max(depth,h*(1-.11*Math.abs(Math.sin(n*1.7+i*2)))*Math.exp(-z*z));
   }
   depth*=shade?1-.55*Math.exp(-(((v-.51)/.081)**2)):1-.37*Math.abs(2*v-1);
   depth=Math.min(1,depth+.025*Math.sin(103*v+n)+.017*Math.sin(169*v));
   for(let x=tip;x<seam;x++){
     let u=(seam-x-1)/length,b=clamp(u*7),k=4*(y*seam+x);
     let opacity=clamp((depth-u)*length*.32+.6)*(1-.65*u*u);
     if(u===0)opacity=1;
     let luma=shade?25:169;
     let glint= Math.exp(-Math.pow((v-.29)*25,2))+.4*Math.exp(-Math.pow((v-.69)*38,2));
     let ridge=(shade?36:29)*glint+Math.sin(47*v+u*3)*5+Math.sin(183*v)*3;
     for(let j=0;j<3;j++){
       let avg=0;
       for(let t=0;t<6;t++)avg+=rim[y*24+t*4+j]/6;
       let base=luma+(shade?[0,11,13]:[0,30,22])[j]+ridge;
       if(!shade)base+=35-74*v;
       a[k+j]=rim[y*24+j]*(1-b)+b*(avg*.42+base*.58);
     }
     a[k+3]=rim[y*24+3]*opacity;
   }
 }
 g.putImageData(img,0,0);
 function streak(x0,x1,y,rgb,r,alpha){
   const grad=g.createLinearGradient(x0,y,x1,y);
   grad.addColorStop(0,rgb+'00');grad.addColorStop(.68,rgb);grad.addColorStop(1,rgb+'00');
   g.fillStyle=grad;g.globalAlpha=alpha;g.beginPath();g.moveTo(x0,y);
   g.quadraticCurveTo(x0+(x1-x0)*.8,y-r*2,x1,y);
   g.quadraticCurveTo(x0+(x1-x0)*.65,y+r*1.5,x0,y);g.fill();
 }
 for(const [i,[v,start,end]] of [[.14,.83,.22],[.33,1,.39],[.46,.97,.16],[.68,.9,.12],[.84,.74,.24]].entries()){
   let y=top+span*v;
   streak(seam-length*start,seam-length*end,y,shade?'#0e1820':'#eafff6',i===2?2.9:1.5,.91);
   streak(seam-length*start,seam-length*(start-.18-.055*Math.sin(n+i)),y-3,shade?'#85a9a7':'#ffffff',.87,.8);
 }
 g.globalAlpha=1;
}
