// Paired outer and inner rails, in native local pixels. Keep the bevels on
// the outside of the blade, and let the last section run right to the point.
const rails=[
 [[18,-54,-66,-40,-112,-17,-126,4,-116,23,-65,39,-9,45],
  [18,-54,-33,-31,-63,-10,-73,5,-62,17,-37,31,-9,45]],
 [[-36,37,-105,29,-146,11,-154,-10,-122,-40,-54,-52,1,-45,40,-21],
  [-36,37,-69,21,-86,9,-85,0,-61,-12,-20,-21,10,-23,40,-21]],
 [[-78,63,-68,-16,-44,-67,-16,-86,6,-89,42,-65,65,-17,68,67],
  [-78,63,-48,-2,-23,-29,-7,-37,5,-38,22,-30,43,1,68,67]],
 [[-78,-78,-67,12,-43,63,-10,90,14,94,49,69,71,14,57,-96],
  [-78,-78,-44,-1,-21,26,-4,36,9,37,28,23,45,-11,57,-96]],
 [[193,-136,39,-118,-101,-72,-192,-6,-206,42,-179,91,-120,114,6,89,189,21],
  [193,-136,92,-105,-10,-46,-58,-1,-62,21,-42,38,-7,44,56,42,189,21]],
 [[335,-56,-26,-59,-222,-45,-310,-22,-329,-1,-308,22,-200,45,-16,58,317,48],
  [335,-56,22,-39,-87,-23,-127,-10,-137,-1,-100,8,-27,21,103,37,317,48]]
];
function make(w,h){let c=document.createElement('canvas');c.width=w;c.height=h;return c}
function blade(g,dir,kind,age){
 const [outer,inner]=rails[dir],rage=kind===2,split=kind===1;
 let colors=rage?['#ce354a','#f66160','#ffb1a0','#fff1da']:['#448f87','#80cfb7','#c5f1df','#fffef5'];
 let big=dir===4,dash=dir===5,art=dir>=4;
 const reverse=big||dash;
 const N=outer.length/2-1;
 const opacity=(art?[1,.98,.91,.74,.52,.34,.19]:[1,.95,.76,.45,.23])[age];
 const width=(art?[.91,1,.73,.47,.26,.14,.08]:[1,.86,.52,.26,.13])[age]*(split?.65:1);
 const start=(art?[0,0,.04,.14,.26,.38,.51]:[0,.04,.19,.34,.47])[age];
 function pos(t,u){
   t=reverse?1-t:t;
   const p=t*N,j=Math.min(N-1,Math.floor(p)),r=p-j;
   return [0,1].map(d=>{
     const a=2*j+d,lo=outer[a]+(outer[a+2]-outer[a])*r,hi=inner[a]+(inner[a+2]-inner[a])*r;
     return lo+(hi-lo)*u;
   })
 }
 function stripe(a,b,offset,size,col,alpha,blur=0){
   if(b<=a)return;
   let points=[a,b];
   for(let i=1;i<N;i++)if(i/N>a&&i/N<b)points.push(i/N);
   points.push(a+(b-a)*.18,a+(b-a)*.75);
   points.sort((a,b)=>a-b);
   let path=new Path2D();
   for(let side of [-1,1]){
     for(let t of points){
       let f=(t-a)/(b-a),k=Math.min(1,f*5.55,(1-f)*4);
       let u=offset+side*size*k;
       let v=pos(t,u);
       path.lineTo(...v)
     }
     points.reverse()
   }
   path.closePath();g.globalAlpha=alpha*opacity;g.shadowColor=col;g.shadowBlur=blur;g.fillStyle=col;g.fill(path);g.shadowBlur=0;
 }
 // A faint full sweep holds the silhouette between the attack and the afterimage.
 stripe(0,1,.39,dash?.4:.45,colors[1],age<2?.26:.11,5);
 let center=.3+.14*width;
 stripe(start,1,center,width*(dash?.47:.54),colors[0],.8,4);
 stripe(start,1,center,width*.48,colors[1],.98);
 stripe(start,.997,center-width*.1,width*.36,colors[2],.98);
 stripe(start+.012,.994,center-width*.18,width*.223,colors[3],.97,3);
 stripe(start+.035,.95,center+width*.18,width*.042,colors[3],.87);
 stripe(start+.065,.83,center+width*.335,width*.052,colors[0],.77);
 stripe(start+.11,.98,center+width*.455,width*.025,colors[2],.83);
 stripe(start+.04,.74,dash?-.027:-.12,.023,colors[2],.54);
 if(split||art){
   stripe(start+.025,.97,split?.87:1.07,width*.068,colors[2],.93,2);
   stripe(start+.18,.87,split?.88:1.08,width*.023,colors[3],.91);
 }
 if(rage||big){
   stripe(start+.04,.45,1.19,.085,colors[1],.91);
   stripe(Math.max(.49,start),.96,1.15,.07,colors[2],.8);
 }
 g.globalAlpha=1;
}
function spin(g,n){
 // An oblique, faceted ring. The near blade moves round it in five phases.
 const phase=[Math.PI,4.55,6.05,7.5,8.86,9.45][n];
 function sweep(center,len,depth,c,alpha){
   let p=new Path2D();
   for(let sign of [-1,1])for(let i=0;i<=20;i++){
     let u=sign===1?1-i/20:i/20,t=center+len*(u-.5),a=Math.sin(u*Math.PI);
     let radius=.78+sign*depth*a;
     p.lineTo(Math.cos(t)*245*radius-4,Math.sin(t)*43*radius-2);
   }
   g.fillStyle=c;g.globalAlpha=alpha*(n===5?.28:1);g.shadowColor=c;g.shadowBlur=4;g.fill(p);g.shadowBlur=0;
 }
 for(let j=0;j<2;j++){
   let angle=phase+j*Math.PI,k=j?.22:1;
   sweep(angle,3.61,.22,'#78b9aa',.47*k);
   sweep(angle,2.87,.19,'#adedd7',.80*k);
   sweep(angle+.14,2.28,.13,'#fffef5',k);
   sweep(angle-.5,2.12,.028,'#ffffff',.78*k);
 }g.globalAlpha=1;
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


