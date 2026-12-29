// Local screen coordinates, 64 pixels per world unit. Two cubic arcs per cut.
const cuts=[
 [[18,-54,-39,-47,-102,-17,-101,10,-100,30,-49,40,-13,44],[-121,-6,-107,15,-49,38,-6,48],[-121,-20,-124,0,-111,16,-65,29]],
 [[-35,36,-93,31,-126,19,-124,-4,-121,-32,-33,-50,36,-20],[-123,-19,-64,-58,7,-33,48,-2],[-66,-34,-36,-39,6,-30,37,-7]],
 [[-78,55,-69,-13,-36,-70,0,-67,39,-65,60,-6,65,67],[24,-51,57,-24,70,38,60,86],[27,-58,50,-35,61,-7,63,25]],
 [[-79,-71,-74,25,-39,76,3,76,46,77,70,11,57,-98],[18,83,62,63,84,-4,57,-94],[41,21,62,-1,68,-33,60,-80]]
];
function paint(g,d,variant,stage){
 const rage=variant===2, split=variant===1;
 const [edge,ice,body,trail]=rage?['#fff3e7','#ffb3a8','#ff464f','#b51d50']:
 split?['#ffffff','#e7fff7','#80ebd2','#36acac']:['#ffffff','#e1fff4','#86dfbd','#369f92'];
 const remnants=[
  [-6,-54,-45,-42,-115,-22,-116,4,-117,24,-46,40,-7,46],
  [-125,-16,-94,-53,9,-41,48,-2],
  [-28,-62,10,-80,38,-37,48,-15,62,16,67,55,60,86],
  [-65,-36,-75,44,-37,82,5,82,58,78,80,2,57,-94]
 ];
 const points=rage&&stage===1?remnants[d]:cuts[d][stage],count=(points.length-2)/6;
 function at(t){
   let q=Math.min(count-1,Math.floor(t*count)),u=t*count-q,v=1-u;
   return [0,1].map(i=>{let j=i+6*q;return points[j]*v*v*v+3*points[j+2]*v*v*u+3*points[j+4]*v*u*u+points[j+6]*u*u*u});
 }
 function dot(t,offset){
   const [x,y]=at(t),a=at(t-.0001),b=at(t+.0001),dx=b[0]-a[0],dy=b[1]-a[1],len=Math.hypot(dx,dy);
   const r=offset*(d===0||d===3?-1:1)/len;
   return [x+dy*r,y-dx*r];
 }
 function stroke(from,to,shift,width,color,alpha=1,skew=0,blur=0){
   let path=new Path2D();
   for(let sign of [1,-1])for(let i=0;i<=90;i++){
     let u=sign===1?i/90:1-i/90,t=from+(to-from)*u;
     let w=Math.pow(Math.sin(Math.PI*u),.82)*(1+skew*(2*u-1));
     let p=dot(t,shift*Math.sin(Math.PI*t)+sign*width*w);
     if(i===0&&sign===1)path.moveTo(...p);else path.lineTo(...p);
   }
   g.globalAlpha=alpha;g.fillStyle=color;g.shadowColor=color;g.shadowBlur=blur;g.fill(path);g.shadowBlur=0;
 }
 if(stage===0){
   let w=split?14:rage?25:22;
   stroke(0,1,0,w+1,body,.46,0,9);
   stroke(.005,.99,-2,w,body,.96,.08);
   stroke(.04,.98,4,w*.72,ice,.98,.09);
   stroke(.015,.97,8,w*.47,edge,1,-.14,3);
   stroke(.17,.85,17,1.6,edge,.96);
   if(!split){
     stroke(.06,.53,-15,3,trail,.72,-.35);
     stroke(.52,.97,-12,3.5,trail,.63,.4);
   }
   stroke(.27,.71,-7,2.2,edge,.82);
   if(split){
     stroke(.08,.96,-24,3.4,ice,.97,.14,2);
     stroke(.21,.77,-29,1.2,body,.84);
   }else{
     stroke(.01,.38,-27,4,body,.91,-.35);
     stroke(.56,.97,-27,4.3,ice,.85,.32);
   }
   stroke(.09,.43,30,1.55,ice,.86);
   stroke(.61,.9,30,1.3,ice,.9);
   if(rage)for(let j=0;j<5;j++)stroke(.06+j*.157,.23+j*.157,-31+(j%2)*6,5,body,.95,.83);
   // Break the trailing edge into fine brush tips instead of two identical points.
   g.save();
   g.globalCompositeOperation='destination-out';
   for(let end of [0,1]){
     let tail=end===(d===1?1:0);
     for(let j=0;j<(tail?4:2);j++){
       let t=end?1:-1, len=(tail?.29:.15)*(1-j*.1), off=(j-1.6)*7;
       let p=dot(end,off),q=dot(end-t*len*.48,off*.84),r=dot(end-t*len,off*.92);
       g.globalAlpha=.86;g.fillStyle='#000';g.beginPath();
       g.moveTo(p[0]-4,p[1]-4);g.quadraticCurveTo(q[0]-1,q[1]-1,...r);
       g.quadraticCurveTo(q[0]+1,q[1]+1,p[0]+4,p[1]+4);g.fill();
     }
   }
   g.restore();
 }else if(rage&&stage===1){
   stroke(.01,.16,3,2.5,body,.76);
   stroke(.13,.3,-4,3,body,.81);
   stroke(.22,.37,10,2,body,.85);
   stroke(d===3?.54:.26,1,0,12,body,.92,.22,4);
   stroke(.52,.98,3,5,ice,.94,.5);
   stroke(.46,.81,-14,2.6,body,.84);
   if(d===3)stroke(.04,.42,0,6,body,.86);
 }else if(stage===2){
   stroke(.02,.67,-6,2.8,body,.79);
   stroke(.25,.92,4,2.2,body,.69);
   stroke(.63,.99,10,1.6,ice,.48);
 }else{
   let w=stage===2?3:split?6:rage?10:8;
   stroke(.01,.98,0,w,body,.84,.28,5);
   stroke(.12,1,2,w*.56,rage?ice:edge,.98,.34);
   stroke(.04,.66,-11,1.8,body,.88);
   stroke(.5,.96,11,1.45,ice,.89);
   if(rage)stroke(.24,.75,-18,2.6,body,.85);
 }
 for(let [t,o,r] of (stage===0?[[.29,-35,2.8],[.34,-39,1.3],[.74,-36,2.1],[.79,-33,1.1]]:[[.21,-16,1.7],[.32,-19,1]])){
   let p=dot(t,o);g.globalAlpha=.94;g.fillStyle=ice;g.beginPath();g.arc(...p,r,0,Math.PI*2);g.fill();
 }
 g.globalAlpha=1;
}
function build(clips){
 let sheet=document.createElement('canvas');sheet.width=7*288;sheet.height=4*256;
 const g=sheet.getContext('2d');let i=0;
 clips.forEach((c,k)=>{
   let unique=[...new Set(c.frames.filter(f=>f.pixelSize[0]>1).map(f=>f.sprite))];
   unique.forEach((key,j)=>{
     let x=i%7*288,y=Math.floor(i/7)*256;
     g.save();g.translate(x+184,y+128);paint(g,Math.floor(k/3),k%3,j);g.restore();
     i++;
   });
 });
 if(i!==28)throw Error('Unexpected slash count');
 for(let n=0;n<i;n++){
   let a=g.getImageData(n%7*288,Math.floor(n/7)*256,288,256).data,solid=0;
   for(let j=3;j<a.length;j+=4)if(a[j]>40){
     let x=(j>>2)%288,y=Math.floor(j/1152);
     if(x<2||x>285||y<2||y>253)throw Error('edge '+n+' '+x+','+y);
     solid++;
   }
   if(solid<100)throw Error('empty '+n);
 }
 document.body.textContent=sheet.toDataURL();
}
