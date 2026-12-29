function bellAtlas(){
 const c=document.createElement('canvas');c.width=768;c.height=384;
 const g=c.getContext('2d');g.scale(2,2);g.lineJoin='round';g.lineCap='round';
 const ink='#173343';
 function fill(d,col,edge=ink,w=1.4){
  const p=new Path2D(d);g.fillStyle=col;g.fill(p);
  if(edge){g.strokeStyle=edge;g.lineWidth=w;g.stroke(p)}
 }
 function dot(x,y,r,col){g.beginPath();g.arc(x,y,r,0,7);g.fillStyle=col;g.fill()}
 function leaf(x,y,s,rot,side){
   g.save();g.translate(x,y);g.rotate(rot);g.scale(s*side,s);
   fill('M0 0 Q-9 -10 -2 -23 Q0 -27 -2 -31 C10 -25 9 -9 0 0Z','#527c77');
   fill('M0 -2 Q-5 -14 0 -27 Q0 -16 3 -13Z','#90aba0',null);
   fill('M0 -1 Q5 -9 6 -18 Q8 -8 0 -1','#377577',null);g.restore();
 }
 function bloom(x,y,s,rot,open){
  g.save();g.translate(x,y);g.rotate(rot);g.scale(s,s);
  if(open){
   fill('M-2 0 C-10 3 -5 11 -11 13 Q-8 17 -4 14 Q0 20 4 14 Q8 17 11 13 C5 11 10 3 2 0Z','#91a8a8');
   fill('M-3 1 Q-6 4 -7 12 Q-3 10 -1 14 Q2 10 6 12 Q3 8 3 3Z','#c6d2cf',null);
   dot(0,16,1.6,'#b8c4a6');
  }else{
   fill('M0 -1 C-11 3 -4 14 0 14 C5 14 10 3 0 -1Z','#a4b9b3');
   fill('M-2 2 Q-6 7 -1 11 L1 2Z','#fff',null);
  }
  fill('M-5 3 Q-3 -3 0 -2 Q4 -2 5 3 L1 1 L-1 4 L-2 1Z','#678b81',ink,.85);
  g.restore()
 }
 for(let i=0;i<8;i++){
   g.save();g.translate((i%4)*96+48,Math.floor(i/4)*96+83);
   let h=[18,35,31,46,54,50,49,50][i],s=h/50;
   g.scale(s*.88,s*.88);
   leaf(-1,3,1.16,-.52,-1);leaf(1,3,1,.55,1);
   let stem=new Path2D('M0 4 C-5 -18 -7 -55 9 -48 Q13 -47 13 -43');
   for(let [col,w] of [[ink,4.5],['#68948b',2]]){g.strokeStyle=col;g.lineWidth=w;g.stroke(stem)}
   bloom(12,-44,.94,.23,i>=3);
   if(i===4)dot(10,-35,3,'#edf5ea');
   g.restore();
 }
 return c;
}
function shards(){
 let c=document.createElement('canvas');c.width=85;c.height=243;let g=c.getContext('2d');
 for(let i=0;i<3;i++){
  g.save();g.translate(42,40+i*81);g.scale(.68,.68);g.rotate([.7,-.55,1][i]);
  let p=new Path2D(i===2?'M0 -22 C-6 -12 -18 -2 -11 10 C-4 23 14 15 12 2 Q11 -6 0 -22':'M0 19 Q-24 -9 -7 -16 Q-3 -18 0 -12 Q9 -23 14 -10 Q17 0 0 19');
  g.fillStyle=['#a4b8b3','#648d84','#789b94'][i];g.fill(p);g.strokeStyle='#255563';g.lineWidth=2;g.stroke(p);
  g.fillStyle='#cad4d1';g.beginPath();g.ellipse(-5,-4,2.6,5,.4,0,7);g.fill();g.restore();
 }return c;
}
