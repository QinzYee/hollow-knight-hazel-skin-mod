// Original paths traced in the coordinate system of the supplied study.
// All paths are rasterised directly into the final 128 px/unit atlas.
const pale='#edf2f5',silver='#b9c7cf',steel='#80949e',ink='#415768',mint='#89e5cd';
let g;
function p(c,d,a=1){g.fillStyle=c;g.globalAlpha=a;g.fill(new Path2D(d));g.globalAlpha=1}
function wash(x,y,X,Y,stops){let c=g.createLinearGradient(x,y,X,Y);stops.forEach(([t,col])=>c.addColorStop(t,col));return c}
function chip(x,y,w,h,angle,c,a){
 g.save();g.translate(x,y);g.rotate(angle);g.scale(w,h);
 p(c,'M-.56 .08 L-.13 -.49 .55 -.14 .14 .33 -.19 .48Z',a);g.restore()
}
function great(n){
 const face=wash(13,85,151,1,[[0,'#eef0f4'],[.21,'#c4cfd6'],[.56,'#899ea9e3'],[1,'#53697845']]);
 const tip=wash(25,96,196,60,[[0,'#f2f5f7'],[.54,'#a4b7c1dd'],[1,'#70889555']]);
 if(n<2){
  if(n===0){
   p(face,'M2 88L7 63 29 36 51 22 32 43 58 23 67 25 97 9 83 26 136 1 142 4 106 31 110 35 86 52 82 69 74 75Q89 88 150 67L147 70 198 61Q116 104 31 109L10 101Z');
   p(steel,'M9 83Q11 57 46 32L27 56 61 30 102 13 73 34Q26 72 47 91L21 88Z',.75);
   p(ink,'M37 69L48 50 89 26 64 47Q27 90 100 85L81 92 50 91Z',.68);
   p(pale,'M2 87L7 66 15 55 11 77 19 74 19 92Q29 102 62 101L37 106 17 103Z');
   p(silver,'M28 48L56 24 39 45 27 70 25 60Z');
   p(mint,'M49 43Q16 86 54 93L82 94 46 96 35 91 31 80 36 62Z');
   p('#d1fff4','M43 54Q27 83 45 90L34 87 33 75Z');
   p(tip,'M19 97Q82 110 198 61Q104 108 30 109Z');
   p('#738994','M64 95L120 83 85 94Z');
  }else{
   p(face,'M2 86L18 49 65 18 61 24 98 12 95 15 163 1Q97 32 87 55L87 77 100 82Q126 87 199 66Q117 106 39 109L16 105Z');
   p(ink,'M39 80L53 54 90 27 126 14Q46 66 86 79L110 86 75 91 44 88Z',.76);
   p(steel,'M21 83L42 43 80 23Q37 61 40 81L64 96 33 92Z');
   p(pale,'M2 85L18 49 63 18 52 34 64 31 34 53 22 75 37 91 21 83 29 98Q48 105 79 100L36 108 16 104Z');
   p('#ffffff','M6 83L18 57 15 75 26 98Z',.96);
   p(silver,'M24 73L34 48 90 16 55 41 45 43Z');
   p('#5f777f','M65 58Q58 80 111 88L80 88 67 81Z');
   p(mint,'M84 31Q28 80 68 90L98 94 51 95 36 84 43 66 56 51Z');
   p('#c6fff1','M72 41L47 68 46 84 41 79 48 62Z');
   p(tip,'M21 97Q71 111 199 66Q120 105 39 109L17 104Z');
   p(steel,'M47 96L117 88 78 96Z',.84);
   p(silver,'M86 39L140 9 128 18Z',.53);
  }
 }else if(n===2){
  p(face,'M1 90L13 55 58 27 64 28Q108 6 197 1Q84 29 74 72L94 86 134 84 185 71Q84 117 12 102Z',.86);
  p(ink,'M8 86L20 59 74 22Q4 90 50 101L30 101 17 95Z');
  p(pale,'M10 72L14 55 56 28 59 30 118 10 83 26 47 42 26 54Z');
  p(silver,'M35 73Q46 37 139 8Q14 64 61 90L89 96 51 94Z');
  p(steel,'M60 73Q63 53 95 33L72 59 69 80Z');
  p(mint,'M25 70L48 47 31 68 29 85 51 99 35 96 23 88Z M44 64L67 39 82 33 54 57Z');
  p(tip,'M43 102Q103 103 186 71L143 91 119 94 104 99 65 105Z');
  p('#d5e1e7','M68 84L101 91 78 90Z M8 82L18 95 29 99 16 98Z',.8);
 }else if(n===3){
  p(face,'M12 75Q38 17 198 2L150 10 96 37 108 26 78 44 85 34 49 57 57 45 28 61Z');
  p(pale,'M29 54Q66 17 147 9L89 25 73 34 76 29Z');
  p(silver,'M4 97Q-2 76 36 51L14 78 16 71Z M23 94Q8 73 72 31L51 55 39 62 39 71 34 66Z');
  p('#8ab9b7','M31 77Q32 54 94 24L54 50 43 67 45 56Z M70 79Q59 69 80 54L73 66Z');
  p(steel,'M6 85L10 99 18 105 10 103Z M25 82Q28 105 81 100L59 105 37 101Z M46 90L72 96 58 95Z M92 97L136 91 106 97Z');
  p(mint,'M44 64L45 81 38 73Z M17 63L32 51 21 64Z',.72);
 }else{
  p(wash(35,40,195,2,[[0,'#738d95aa'],[.55,'#c6d5dc'],[1,'#607d8744']]),n===4?'M75 26Q101 7 197 3L142 9 102 20 113 14Z M51 36L96 18 68 34 78 26Z':'M87 16Q137 3 193 4L147 9 121 8Z',.85);
  let chips=n===4?[[12,82,9,4,1.26],[38,67,13,4,1.1],[30,51,16,5,-.89],[49,48,11,6,-.57],[64,36,22,3,-.54],[54,57,10,4,-1.1],[86,31,12,3,-.9],[113,23,18,3,-.42],[132,20,9,4,-.26],[50,76,7,3,1.2],[49,101,16,4,.61],[106,97,12,3,0],[74,99,6,2,.15],[21,67,15,3,-1.02]]:[[14,101,9,3,1.36],[31,47,22,3,-.58],[36,51,13,3,-.45],[69,41,11,4,-.73],[84,28,17,4,-.31],[109,20,13,3,-.25],[128,16,15,4,0],[152,19,8,3,-.23],[64,33,6,3,-.5]];
  chips.forEach(([x,y,w,h,t],i)=>chip(x,y,w,h,t,[steel,silver,mint,steel][i%4],n===4?.82:.6))
 }
}

function dash(n){
 const light=wash(2,17,199,17,[[0,'#eff4f8'],[.17,'#c6d1d6'],[.5,'#758b94ce'],[1,'#40576a33']]);
 if(n<3){
  const body=[
   'M1 17L6 12 24 9 21 7 86 3 189 1 198 2 115 6 107 9 65 12 52 17 67 21 111 22 108 25 197 31 150 32 154 35 54 34 52 31 22 30 22 27 3 22Z',
   'M2 16L19 10 60 5 158 1 199 2 195 4 94 7 80 12 64 15 78 20 123 24 109 25 193 30 134 32 71 30 25 27 1 21Z',
   'M1 20L8 16 34 11 132 3 194 3 100 9 82 13 62 17 75 21 117 26 107 27 159 32 60 30 14 26Z'
  ];
  p(light,body[n]);
  p('#526a75','M10 18L29 13 138 6 94 10 58 14 52 20 111 23 77 26 27 22Z',.78);
  p(pale,n===0?'M1 17L7 12 31 9 19 12 36 13 34 17 4 19 11 22 39 23 45 27 17 26 3 22Z':n===1?'M2 16L19 11 28 11 20 14 21 18 47 20 23 22 2 21Z':'M3 19L14 15 38 12 35 17 13 21 23 25 10 24Z');
  p(silver,'M8 20L50 19 49 22 63 24 18 22Z M25 12L70 7 47 13Z');
  p('#344a58','M39 15L58 13 53 19 40 19Z',.68);
  p(mint,n===0?'M98 7L62 11 55 16 56 20 83 24 54 23 49 19 51 14 57 11Z':'M90 8L63 13 56 17 61 21 54 20 52 17 59 12Z');
  p('#d7fff2','M55 14L52 19 56 21 51 19 52 15Z');
  p(light,n===0?'M23 28L78 27 150 30 125 33 27 30Z M44 5L185 1 82 5Z':'M22 24L97 25 137 30 47 27Z');
  p(steel,'M17 14L25 13 23 16 14 17Z M91 25L120 26 105 28Z',.76)
 }else if(n===3){
  p(light,'M2 33L17 23 55 15 62 16 81 11 137 6 197 8 129 14 119 17 66 19 60 23 24 27 13 34Z');
  p(silver,'M8 30L32 20 96 13 64 17 66 19 19 25Z');
  p(mint,'M92 12L148 8 119 12Z',.7);
 }else{
  if(n===4)p(light,'M6 31L37 22 28 20 91 10 152 6 182 10 143 11 126 15 58 19 41 25Z',.74);
  for(let i=0;i<(n===4?23:n===5?17:10);i++){
   let x=6+(i*61)%183,y=24-13*Math.sin(x/98)+Math.sin(i*13.2)*4;
   chip(x,y,(n===4?17:n===5?9:5)*(.65+.3*Math.cos(i)),n===6?1.3:2.6,-.18+.2*Math.sin(i),[steel,mint,silver,ink][i%4],n===6?.49:.77)
  }
 }
}
function cyclone(n){
 const phase=[3.16,4.63,6.2,7.55,8.85,9.4][n];
 // Outer and inner contour taper independently, leaving the breaks in the orbit.
 function arc(mid,len,outer,inner,c,alpha,cut=.09){
   let path=new Path2D();
   for(let side of [1,-1])for(let j=0;j<=96;j++){
     let u=side>0?j/96:1-j/96,t=mid+len*(u-.5);
     let w=Math.min(1,u/cut,(1-u)/cut);
     let radius=(outer+inner)/2+side*(outer-inner)/2*w;
     let x=Math.cos(t),y=Math.sin(t);
     let corner=Math.pow(Math.abs(x),18)*(1-Math.abs(y)*1.9);
     path.lineTo(100+(92*x+7*Math.sign(x)*corner)*radius,18+17*y*(.46+.54*radius));
   }
   g.globalAlpha=alpha;g.fillStyle=c;g.fill(path);g.globalAlpha=1
 }
 if(n<5)for(let back of [1,0]){
   if(n===4&&back)continue;
   let t=phase+back*Math.PI,k=back?.61:1;
   arc(t,2.98,1,.48,ink,.66*k);
   arc(t+.024,2.83,.955,.575,steel,.7*k);
   arc(t-.79,1.31,.98,.84,silver,.49*k,.27);
   arc(t-.58,1.43,.69,.49,ink,.71*k,.22);
   arc(t+.08,2.55,.86,.64,silver,.89*k);
   arc(t+.21,2.17,.824,.693,pale,.97*k,.19);
   arc(t-.27,1.45,.66,.612,'#dbfbf3',.9*k);
   arc(t+.78,.82,.88,.76,'#a3b4be',.9*k);
   arc(t-.96,.76,.73,.56,steel,.92*k);
   arc(t+.52,1.11,.78,.76,'#fff',.95*k);
   arc(t-.35,.95,.595,.54,'#8fd9cc',.42*k);
   arc(t+.14,.62,.95,.91,silver,.83*k);
   arc(t-.47,.77,.76,.66,pale,.82*k,.44);
   arc(t+.94,.79,.69,.49,steel,.89*k,.24);
   arc(t+1.13,.57,.73,.58,silver,.7*k,.37);
 }
 if(n>=4){
   for(let i=0;i<(n===5?44:32);i++){
     let t=n===5?i*2.4:-1.8+i*.1,r=.75+.2*Math.sin(5*i);
     let x=100+96*r*Math.cos(t),y=18+16*(.64+.36*r)*Math.sin(t);
     chip(x,y,(n===5?3.9:7)*(1+.49*Math.cos(i)),n===5?1.7:3.1,.3*Math.cos(i)-.4,[mint,steel,silver,ink][i%4],n===5?.57:.87);
   }
 }
}
function canvas(w,h){let c=document.createElement('canvas');c.width=w;c.height=h;return c}
function unique(clips){return [...new Map(clips.flatMap(c=>c.frames).filter(f=>f.pixelSize[0]>1).map(f=>[f.sprite,f])).values()]}
function swords(clips){
 const out=canvas(3360,3680);g=out.getContext('2d');
 unique(clips).forEach((f,i)=>{
  let [l,b,r,t]=f.worldBounds;
  const [j,w,h,cols,y]=i<6?[i,1024,640,2,0]:i<13?[i-6,1408,320,2,1920]:[i-13,1120,240,3,3200];
  const x=j%cols*w,top=y+Math.floor(j/cols)*h;
  g.save();g.translate(x+w/2+l*128,top+h/2-t*128);g.scale((r-l)*128/200,(t-b)*128/(i<6?110:36));
  if(i<6)great(i);else if(i<13)dash(i-6);else cyclone(i-13);
  g.restore();check(x,top,w,h,f.sprite);
 });return out
}
function check(x,y,w,h,key){
 const a=g.getImageData(x,y,w,h).data;
 let count=0;
 for(let k=3;k<a.length;k+=4)if(a[k]>14){
   let u=(k>>2)%w,v=Math.floor(k/(4*w));
   if(u<2||u>=w-2||v<2||v>=h-2)throw Error('Clipping '+key+' '+u+' '+v);
   count++
 }
 if(count<30)throw Error('Empty '+key)
}

function ordinary(d,mode,stage){
 const rage=mode===2,split=mode===1;
 const [deep,mid,light,shine,glint]=rage?['#741932','#b72835','#e54c4d','#ff9290','#ffcbc2']:['#26374a','#516174','#9baab6','#e7edf0','#abebd9'];
 const shapes=[
  [[98,3,54,9,9,24,7,54,5,74,32,87,74,94],[98,3,74,15,40,31,38,55,36,69,49,80,74,94]],
  [[67,94,19,88,1,65,5,42,12,3,72,-6,98,34],[67,94,44,83,34,68,36,53,39,32,79,29,98,34]],
  [[4,95,8,52,20,2,49,2,78,1,93,43,96,96],[4,95,18,65,34,32,48,31,65,30,83,60,96,96]],
  [[6,7,8,62,24,95,50,96,80,97,96,54,92,2],[6,7,16,45,34,69,49,69,70,69,86,43,92,2]]
 ];
 const end=[
 [[2,14,18,39,39,56,98,80],[2,14,30,32,56,46,98,80]],
 [[3,10,42,9,77,30,98,91],[3,10,45,36,66,48,98,91]],
 [[4,2,59,29,91,61,70,98],[4,2,33,32,48,70,70,98]],
 [[85,2,99,39,79,76,4,98],[85,2,60,36,48,69,4,98]]
 ];
 const fade=[
  [[93,2,2,16,0,77,80,98],[93,2,40,29,21,55,80,98]],
  [[2,6,37,4,76,30,98,95],[2,6,34,32,55,63,98,95]],
  [[4,2,62,14,95,63,85,99],[4,2,29,32,61,69,85,99]],
  [[83,1,98,31,79,80,3,98],[83,1,63,37,48,62,3,98]]
 ];
 const pair=stage===2?fade[d]:stage&&(!rage||d===1||d===2)?end[d]:shapes[d];
 function sample(points,t){
  let n=(points.length-2)/6,k=Math.min(n-1,Math.floor(n*t)),s=n*t-k,r=1-s;
  return [0,1].map(j=>{let i=k*6+j;return points[i]*r*r*r+3*points[i+2]*r*r*s+3*points[i+4]*r*s*s+points[i+6]*s*s*s})
 }
 function stroke(a,b,l,r,c,opacity=1,bias=0,taper=.16){
  let path=new Path2D();
  for(let side of [-1,1])for(let j=0;j<=70;j++){
   let u=side<0?j/70:1-j/70,t=a+(b-a)*u;
   let o=sample(pair[0],t),h=sample(pair[1],t);
   let v=(l+r)/2+(r-l)*side*.5*Math.min(1,u/taper,(1-u)/taper)+bias*(u-.5);
   path.lineTo(o[0]+(h[0]-o[0])*v,o[1]+(h[1]-o[1])*v)
  }
  g.fillStyle=c;g.globalAlpha=opacity;g.fill(path);g.globalAlpha=1
 }
 if(stage&&rage){
   if(stage===2){
     for(let i=0;i<6;i++){
       let a=[.02,.31,.18,.51,.14,.39][i];
       stroke(a,[.47,.98,.74,.88,.39,.77][i],-.28+i*.32,.01+i*.32,i%2?mid:light,.83-i*.055,.27,.39)
     }
   }else{
     stroke(.32,.99,.08,.81,deep,.83);
     stroke(.42,.99,.02,.62,mid,.98);
     stroke(.35,.91,.12,.46,light,.93);
     stroke(.56,.98,.01,.17,shine,.83);
     stroke(.22,.54,.34,.46,light,.84,-.23);
     for(let i=0;i<6;i++)stroke(.03+i*.054,.13+i*.057,.16+i*.082,.28+i*.085,i%2?mid:light,.91,.24,.35)
   }
   return
 }
 if(stage){
   stroke(0,1,0,1,deep,.65);
   stroke(.05,.99,.16,.91,mid,.93);
   stroke(.17,.98,.19,.67,light,.93);
   stroke(.33,.97,.27,.51,shine,1,-.15);
   stroke(.14,.72,.65,.74,glint,.82,.14);
   stroke(.18,.84,.03,.12,light,.8,.09);
   return
 }
 const size=split?.62:1;
 stroke(0,1,0,size,deep,.88,0,.015);
 stroke(.015,.99,.02,size*.82,mid,1,0,.05);
 stroke(.06,.92,.01,size*.57,light,.97,.08);
 stroke(.15,.83,0,size*.34,shine,1,-.06);
 stroke(.27,.70,.03,.16,glint,.9,.12);
 stroke(.38,.82,.36,.52,shine,.92,-.13);
 stroke(.23,.73,.61,.73,glint,.9,-.19);
 stroke(.34,.56,.54,.64,glint,.9,.18);
 stroke(.51,.94,.84,.94,mid,.93,-.21);
 stroke(.04,.46,.31,.44,deep,.58,-.31);
 stroke(.13,.35,.57,.66,light,.8,-.28);
 stroke(.53,.91,.24,.33,light,.81,.14);
 if(split){
  stroke(.035,.96,.78,.94,glint,.88,-.02);
  stroke(.18,.82,.69,.77,deep,.96);
 }
 for(let i=0;i<7;i++){
   let a=.022+i*.08;
   stroke(a,a+.23,.13+i*.117,.165+i*.117,i%2?light:shine,.75,-.23,.28)
 }
 if(rage){
  stroke(.02,.39,.82,1.19,mid,.95,-.42);
  stroke(.07,.43,.43,.78,light,.98,-.43);
  stroke(.56,.96,.48,.87,mid,.98,.42);
  stroke(.69,.99,.23,.47,light,.88,.22);
  stroke(.17,.75,.25,.38,light,.72,.24);
 }
}
function basics(clips){
 const out=canvas(4032,2048);g=out.getContext('2d');
 unique(clips).forEach((f,i)=>{
  const [l,b,r,t]=f.worldBounds,d=Math.floor(i/7),j=i%7,mode=Math.min(2,Math.floor(j/2)),stage=j===6?2:j%2;
  let x=j*576,y=d*512;
  g.save();g.translate(x+368+l*128,y+256-t*128);
  g.scale((r-l)*1.28,(t-b)*1.28);
  if(stage&&d===3&&!mode){g.translate(49,0);g.scale(.51,.78)}
  ordinary(d,mode,stage);g.restore();check(x,y,576,512,f.sprite)
 });return out
}
async function pack(basic,art){
 document.body.textContent=[basics(basic),swords(art)].map(c=>c.toDataURL().split(',')[1]).join('|');
}
