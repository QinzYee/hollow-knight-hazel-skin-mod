// A few long planes on the impact edge. The return edge is a continuous curve.
// Each path is sampled in matched sections so strokes stay on the same arc as they fade.
const rails=[
 [[20,-53,-96,-53,-132,23,-79,53,-9,43],
  [20,-53,-38,-27,-72,5,-45,26,-9,43]],
 [[-35,37,-138,37,-154,11,-161,-53,-80,-53,0,-41,37,-22],
  [-35,37,-72,19,-85,5,-75,-10,-43,-19,0,-24,37,-22]],
 [[-78,63,-67,-18,-41,-69,0,-89,39,-68,61,-18,68,67],
  [-78,63,-50,5,-28,-25,0,-37,27,-24,49,8,68,67]],
 [[-78,-78,-66,12,-38,69,5,93,47,68,66,3,57,-96],
  [-78,-78,-41,-1,-20,26,6,37,30,20,45,-10,57,-96]],
 [[99,-132,-173,-51,-213,106,-27,99,180,27],
  [99,-132,-12,-58,-61,11,-7,41,180,27]],
 [[335,-56,-21,-57,-247,-40,-329,-2,-246,38,-36,55,317,48],
  [335,-56,32,-33,-88,-15,-131,-1,-92,12,45,31,317,48]]
];
function rail(p,t,sharp){
 let n=p.length/2-1,q=Math.max(0,Math.min(1,t))*n,i=Math.min(n-1,Math.floor(q)),u=q-i;
 return [0,1].map(d=>{
   const at=k=>p[2*Math.max(0,Math.min(n,k))+d];
   let a=at(i),b=at(i+1);
   if(sharp)return a+(b-a)*u;
   return a+(b-a)*u*u*(3-2*u)+.48*u*(1-u)*((1-u)*(b-at(i-1))-u*(at(i+2)-a));
 })
}
function make(w,h){let c=document.createElement('canvas');c.width=w;c.height=h;return c}
function blade(g,dir,kind,age){
 const [outer,inner]=rails[dir],rage=kind===2,split=kind===1;
 let colors=rage?['#ce354a','#f66160','#ffb1a0','#fff1da']:['#448f87','#80cfb7','#c5f1df','#fffef5'];
 let big=dir===4,dash=dir===5,art=dir>=4;
 const reverse=big||dash;
 const N=outer.length/2-1;

 const sharp=dir<2||big;
 const opacity=(art?[1,1,.94,.82,.64,.45,.33]:[1,.96,.78,.5,.29])[age];
 const width=(art?[.9,1,.75,.45,.24,.13,.07]:[1,.88,.59,.32,.18])[age]*(split?.7:1);
 const start=(art?[0,0,.06,.23,.43,.6,.68]:[0,.035,.18,.35,.5])[age];
 function pos(t,u){
   if(reverse)t=1-t;
   let a=rail(outer,t,sharp),b=rail(inner,t,false);
   return a.map((v,i)=>v+(b[i]-v)*u);
 }
 function strip(a,b,l,h,c,alpha=1,blur=0,tip=.12){
   if(b<=a)return;
   let p=new Path2D(),center=(l+h)/2;
   for(let side of [l,h])for(let j=0;j<=96;j++){
     let f=side===l?j/96:1-j/96,t=a+(b-a)*f;
     let taper=tip?Math.min(1,f/tip,(1-f)/tip):1;
     p.lineTo(...pos(t,center+(side-center)*taper));
   }
   p.closePath();g.fillStyle=colors[c];g.globalAlpha=opacity*alpha;
   g.shadowColor=colors[c];g.shadowBlur=blur;g.fill(p);g.shadowBlur=0;
 }
 const inset=.26*(1-width),lim=art&&age>=4?.985:1;
 function ink(a,b,l,h,c,alpha,blur,tip){strip(start+(lim-start)*a,start+(lim-start)*b,inset+width*l,inset+width*h,c,alpha,blur,tip)}
 if(age<3)strip(.01,.99,.02,.93,1,.13,5);
 if(!(art&&age>=5)){
   ink(0,1,0,1,0,.93,2,0);
   ink(.005,.995,0,.82,1,1,1,.04);
   ink(.018,.973,.008,.57,2,.97,1,.07);
   ink(.045,.948,.014,rage?.20:.25,3,.98,2,.1);
   ink(.11,.69,.36,.49,3,.8,0,.14);
   ink(.3,.85,.50,.59,1,.78,0,.11);
   ink(.36,.91,.67,.76,2,.95,0,.12);
   ink(.13,.47,.73,.94,0,.87,0,.21);
   ink(.55,.94,.82,1.07,0,.8,0,.19);
   ink(.59,.95,.85,.94,2,.84,0,.14);
   ink(.08,.3,.12,.24,2,.9,0,.08);
   ink(.2,.38,.015,.095,3,.95,0,.13);
   if(split||art)strip(start+.05,.96,split?.83:1.09,split?.91:1.16,2,.94,1,.19);
   // Chisel strokes cross the bands obliquely, without cutting across the outer edge.
   function brush(a,b,root,end,thick,color,alpha){
     const p=new Path2D();
     for(let side of [-1,1])for(let i=0;i<=40;i++){
       let v=side<0?i/40:1-i/40;
       let t=start+(lim-start)*(a+(b-a)*v);
       let w=root+(end-root)*v+side*thick*Math.min(1,v*10,(1-v)*1.35);
       p.lineTo(...pos(t,inset+w*width))
     }
     g.shadowBlur=0;g.fillStyle=colors[color];g.globalAlpha=opacity*alpha;g.fill(p);
   }
   brush(.26,.055,.28,.07,.094,1,.86);
   brush(.31,.085,.61,.32,.13,1,.96);
   brush(.33,.07,.82,.59,.085,2,.96);
   brush(.52,.17,.34,.13,.072,3,.95);
   brush(.66,.34,.47,.26,.077,1,.85);
   brush(.48,.82,.09,.30,.068,2,.97);
   brush(.76,.49,.66,.41,.096,0,.82);
   brush(.60,.94,.62,.27,.09,2,.96);
   brush(.71,.97,.40,.18,.052,3,.98);
   brush(.41,.25,1.05,1.29,.09,0,.82);
   brush(.58,.84,1.02,1.28,.058,1,.86);
   if(rage){
     brush(.43,.1,.51,.15,.15,1,.92);
     brush(.55,.24,.28,.055,.072,1,.98);
     brush(.78,.46,.42,.16,.13,1,.93);
     brush(.57,.87,.87,1.43,.15,0,.98);
     brush(.38,.17,.88,1.5,.14,1,.92);
     brush(.29,.07,.69,1.17,.13,1,.98);
   }
 }
 if(rage){
   ink(.08,.43,.46,.69,0,.85,0,.19);
   ink(.16,.57,.43,.51,2,.9,0,.12);
   ink(.32,.69,.77,1.04,0,.96,0,.24);
   ink(.45,.7,.83,.94,1,.95,0,.18);
   ink(.57,.8,.54,.71,0,.97,0,.11);
   ink(.62,.89,.32,.4,3,.8,0,.17);
   ink(.645,.93,.91,1.21,1,.86,0,.22);
   ink(.12,.33,.81,1.13,1,.9,0,.27);
   if(age>=2)for(let i=0;i<9;i++){
     let t=.03+i*.054,l=.15+(i*5%8)*.092;
     if(t<start)strip(t,t+.027+i%3*.015,l,l+.13,i%2,.98,0,.27)
   }
 }
 if(art&&age>=3){
   // Broken brush ends follow the returning edge; no independent radial burst.
   for(let i=0;i<19;i++){
     const t=.04+(i*.137+dir*.03)% .89,offset=.12+.77*((i*7)%17)/17;
     const len=.016+.033*((i*5)%9)/9;
     if(t>start+.05&&age<5)continue;
     strip(t,t+len,offset,offset+.07+(i%3)*.03,i%3,.94,0,.29);
   }
   if(age>=5)strip(start,.99,.23,.35,2,.88,1,.3);
 }
 g.globalAlpha=1;
}
function spin(g,n){
 // A smooth oblique ring. The near blade moves round it in five phases.
 const phase=[Math.PI,4.55,6.05,7.5,8.86,9.45][n];
 function sweep(center,len,depth,c,alpha){
   let p=new Path2D();
   for(let sign of [-1,1])for(let i=0;i<=100;i++){
     let u=sign===1?1-i/100:i/100,t=center+len*(u-.5),a=Math.sin(u*Math.PI);
     let radius=.78+sign*depth*a;
     p.lineTo(Math.cos(t)*245*radius-4,Math.sin(t)*43*radius-2);
   }
   g.fillStyle=c;g.globalAlpha=alpha*(n===5?.06:n===4?.7:1);g.shadowColor=c;g.shadowBlur=4;g.fill(p);g.shadowBlur=0;
 }
 for(let j=0;j<2;j++){
   let angle=phase+j*Math.PI,k=j?.22:1;
   sweep(angle,3.61,.22,'#78b9aa',.47*k);
   sweep(angle,2.87,.19,'#adedd7',.80*k);
   sweep(angle+.14,2.28,.13,'#fffef5',k);
   sweep(angle-.5,2.12,.028,'#ffffff',.78*k);
 }
 if(n>=4)for(let i=0;i<42;i++){
   let t=i*2.39996,r=.69+(i%7)*.047;
   if(n===4&&Math.cos(t)<-.2)continue;
   g.save();g.translate(Math.cos(t)*237*r-4,Math.sin(t)*43*r);
   g.rotate(Math.atan2(43*Math.cos(t),-237*Math.sin(t)));
   g.globalAlpha=(n===4?.8:.48)*(.5+(i%5)/10);g.fillStyle=['#448f87','#80cfb7','#c5f1df'][i%3];
   g.beginPath();g.moveTo(-5-i%6,0);g.lineTo(1,-1-i%3);g.lineTo(6,0);g.lineTo(-1,2);g.fill();g.restore()
 }
 g.globalAlpha=1;
}
function renderSheet(art){
 let w=art?704:288,h=art?336:256,cols=art?2:7,count=art?19:56;
 let c=make(cols*w,Math.ceil(count/cols)*h),g=c.getContext('2d');
 for(let i=0;i<count;i++){
   let x=i%cols*w,y=Math.floor(i/cols)*h;
   g.save();g.translate(x+(art?352:184),y+(art?168:128));
   if(art){
     if(i<6)blade(g,4,0,i);
     else if(i<13)blade(g,5,0,i-6);
     else spin(g,i-13)
   }else{
     let j=i%7;
     blade(g,Math.floor(i%28/7),Math.min(2,Math.floor(j/2)),j===6?4:(j%2)*2+(i>=28?1:0))
   }
   g.restore();
   let data=g.getImageData(x,y,w,h).data,solid=0;
   for(let j=3;j<data.length;j+=4)if(data[j]>18){
     let u=(j>>2)%w,v=Math.floor(j/(4*w));
     if(u<2||u>=w-2||v<2||v>=h-2)throw Error('edge '+art+' '+i+' '+u+','+v);
     solid++;
   }
   if(solid<30)throw Error('empty '+i);
 }
 return c;
}
try{document.body.textContent=[bellAtlas(),shards(),renderSheet(false),renderSheet(true)].map(c=>c.toDataURL().split(',')[1]).join('|')}
catch(e){document.body.textContent=e.message}
