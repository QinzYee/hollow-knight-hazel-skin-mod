// Curves in the original sprite bounds. Parameter travels from top tip to lower tip.
function ribbon(o,h){
 function point(c,t){
  let k=t<.5?0:6,u=t*2-k/6,v=1-u;
  return [0,1].map(j=>c[k+j]*v**3+3*c[k+j+2]*u*v*v+3*c[k+j+4]*u*u*v+c[k+j+6]*u**3)
 }
 return (a,b,l,r,color,alpha=1,bias=0)=>{
  let path=new Path2D();
  for(let side of [-1,1])for(let i=0;i<=150;i++){
    let u=side<0?i/150:1-i/150,t=a+(b-a)*u,A=point(o,t),B=point(h,t);
    let s=(l+r)/2+(r-l)/2*side*Math.pow(Math.sin(Math.PI*u),.75)+bias*(u-.5);
    path.lineTo(A[0]+(B[0]-A[0])*s,A[1]+(B[1]-A[1])*s)
  }
  g.fillStyle=color;g.globalAlpha=alpha;g.fill(path);g.globalAlpha=1
 }
}
function sweep(n,isDash){
 const X=isDash?198:[139,172,191,198,198,198][n],Y=isDash?[31,30,28][n]:[63,68,69,73,75,76][n];
 let r=isDash? ribbon([X,2,101,-.5,2,3,2,17,2,30,103,35,198,Y],[X,2,127,3,61,8,61,17,61,26,138,30,198,Y]):
 ribbon([X,1,68,10,3,48,3,84,3,116,99,107,198,Y],[X,1,101,18,59,53,59,72,59,96,126,84,198,Y]);
 if(n<3){
  g.save();if(isDash&&n===2){g.translate(0,2);g.scale(.93,.89)}
  g.globalAlpha=1;
  r(0,1,0,1,ink,.79);
  r(.01,.995,.008,.86,'#889aa7',.97,.08);
  r(.025,.99,.015,.58,'#bfccd4',.98,-.02);
  r(.14,.94,.015,.35,'#d2dce1',.93,.09);
  r(.15+.055*n,.82+.05*n,.012,.17,pale,.97,-.06);
  r(.29,.65,.042,.084,'#fff',.98);
  r(.05,.61,.19,.26,'#f3f7f8',.81,-.23);
  r(.27,.95,.3,.43,steel,.86,.26);
  r(.55,.97,.22,.31,pale,.88,-.19);
  r(.1,.68,.49,.62,'#617987',.84,-.19);
  r(.15+.05*n,.84,.55,.635,'#a2e3d6',.96,-.19);
  r(.24,.56,.552,.582,'#e0fcf6',.92,-.12);
  r(.43,.94,.69,.78,'#b1c1cb',.95,.13);
  r(.11,.47,.76,.84,silver,.8,-.16);
  r(.35,.66,.86,.94,'#647987',.89);
  r(.55,.86,.86,.907,silver,.7,-.14);
  for(let i=0;i<6;i++)r(.07+i*.09,.38+i*.098,.11+i*.11,.129+i*.11,i%2?pale:steel,.72,.21);
  g.restore()
 }else{
  let k=n-3;
  for(let i=0;i<6;i++){
   let a=.009+i*.048,b=[.65,.57,.49,.68,.46,.55][i]-k*.09;
   if(b>a)r(a,b,.02+i*.16,.02+i*.16+[.14,.113,.081,.062,.041,.03][i]/(1+k),[silver,pale,steel,silver,'#97dacc',steel][i],.96-k*.19,-.1)
  }
  for(let i=0;i<5-k;i++)r(.51+i*.045,.63+i*.066,.11+i*.18,.18+i*.18,i===1?pale:silver,.82-k*.22,.08)
 }
}
function great(n){sweep(n,false)}
function dash(n){
 if(n<3)return sweep(n,true);
 const r=ribbon([1,33,5,16,48,9,89,5,120,2,164,2,199,4],[1,33,12,25,53,22,89,20,127,18,153,7,199,4]);
 let k=n-3;
 for(let i=0;i<6;i++){
   let a=.014+i*.031+k*.044,b=.998-i*.042-k*.04;
   r(a,b,i*.16,i*.16+[.28,.2,.27,.34,.16,.14][i]/(1+k*.52),[steel,silver,pale,silver,'#a1ddd2',steel][i],.95-k*.21,.19)
 }
}
function cyclone(n){
 const phase=[3.16,4.63,6.2,7.55,8.85,9.4][n];
 // Outer and inner contour taper independently, leaving the breaks in the orbit.
 function arc(mid,len,outer,inner,c,alpha,cut=.09){
   let path=new Path2D();
   for(let side of [1,-1])for(let j=0;j<=96;j++){
     let u=side>0?j/96:1-j/96,t=mid+len*(u-.5);
     let w=Math.pow(Math.sin(Math.PI*u),.53);
     let radius=(outer+inner)/2+side*(outer-inner)/2*w;
     let x=Math.cos(t),y=Math.sin(t);
     
     path.lineTo(100+(99*x)*radius,18+17*y*(.46+.54*radius));
   }
   g.globalAlpha=alpha;g.fillStyle=c;g.fill(path);g.globalAlpha=1
 }
 if(n===5){for(let t of [0,Math.PI]){arc(t,1.66,1,.69,steel,.39);arc(t,1.29,.91,.79,silver,.29)}return}for(let back of [1,0]){
   
   let t=phase+back*Math.PI,k=back?.61:1;
   arc(t,2.98,1,.48,ink,.66*k);
   arc(t+.024,2.83,.955,.575,steel,.7*k);
   arc(t-.79,1.31,.98,.84,silver,.49*k,.27);
   arc(t-.58,1.43,.69,.49,ink,.71*k,.22);
   arc(t+.08,2.75,.885,.625,silver,.89*k);
   arc(t+.21,2.01,.802,.717,pale,.91*k,.19);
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
}



