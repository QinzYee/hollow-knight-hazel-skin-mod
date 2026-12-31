using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Collections.Generic;
class Hair72 {
 static int[] rootsX={94,101,98,96,85,84,84,84,82,82},rootsY={74,66,66,67,108,107,105,162,162,162};
 // Each row specifies the centre of the second twist and the taper.
 // No ambient wind. Release inherits lateral velocity from the preceding roll.
 static float[,] keys={{-1,20,1,36},{-3,20,-5,35},{-2,20,-3,36},{-1,20,0,36},{6,18,7,34},{7,18,10,33},{8,18,13,32},{15,13,26,21},{18,10,32,12},{19,4,34,-12}};
 static Color ink=Color.FromArgb(18,17,34);
 static void Twist(Graphics g,float x,float y,float angle,float w,float h,bool tip){
  var state=g.Save();g.TranslateTransform(x,y);g.RotateTransform(angle);
  using(var p=new GraphicsPath()){
   p.AddBezier(-w,0,-w,-h*.93f,-w*.42f,-h,w*.35f,-h*.87f);
   p.AddBezier(w*.35f,-h*.87f,w*1.08f,-h*.72f,w*1.2f,h*.25f,w*.85f,h*.72f);
   if(tip)p.AddBezier(w*.85f,h*.72f,w*.45f,h*1.04f,-w*.06f,h*1.43f,-w*.66f,h*1.05f);
   else p.AddBezier(w*.85f,h*.72f,w*.27f,h*1.16f,-w*.65f,h*.73f,-w*.89f,h*.35f);
   p.CloseFigure();
   using(var b=new SolidBrush(Color.FromArgb(153,170,189)))g.FillPath(b,p);
   var clip=g.Save();g.SetClip(p);
   using(var b=new SolidBrush(Color.FromArgb(194,209,215)))g.FillEllipse(b,-w*1.22f,-h*1.38f,2.17f*w,1.91f*h);
   using(var b=new Pen(Color.FromArgb(154,201,192),1.6f))g.DrawBezier(b,-w,-h*.42f,-.3f*w,h*.04f,.22f*w,-.33f*h,.9f*w,.26f*h);
   g.Restore(clip);
   using(var b=new Pen(ink,1.95f)){b.LineJoin=LineJoin.Round;g.DrawPath(b,p);}
  }
  g.Restore(state);
 }
 static void Main(string[] args){
  string dir=args[0],target=args[1]+"/Birth.png";
  var page=new Bitmap("dist/HazelKnight-1.0.0-test71/BepInEx/plugins/HazelKnight/Birth.png");
  var orig=new Bitmap("result_show/1.0/birth-71/ledge.png");
  var proof=new Bitmap(1344,912);var frames=new List<Bitmap>();
  using(var pg=Graphics.FromImage(proof)){
   pg.Clear(Color.FromArgb(73,93,119));
   for(int k=0;k<10;k++){
    int j=k+31,X=4+j%8*232,Y=4+j/8*216,ox=rootsX[k],oy=rootsY[k];
    var rect=new Rectangle(X,Y,224,208);var old=page.Clone(rect,PixelFormat.Format32bppArgb);var frame=(Bitmap)old.Clone();
    bool hang=k<4,fall=k>=7;
    for(int y=0;y<44;y++)for(int x=-14;x<45;x++){
     bool clear=hang?y>=13+x*.36 && x>=-12 && x<=(y<28?8:5) && (y<32 || x<4):
      fall?y>=Math.Max(5,11-.4*x) && x>=-5 && x<36 && y<28:
      y>=Math.Max(6,13-.32*x) && x>=-5 && x<=(y<18?21:(k==6?18:22)) && y<28;
     if(!clear)continue;
     var c=old.GetPixel(ox+x,oy+y);
     if(c.G>222 || c.R>c.G+19 || (!hang && !fall && x>=17 && y>17 && c.G<48))continue;
     frame.SetPixel(ox+x,oy+y,Color.Transparent);
    }
    using(var g=Graphics.FromImage(frame)){
     g.SmoothingMode=SmoothingMode.AntiAlias;g.TranslateTransform(ox+.5f,oy+.5f);
     using(var pen=new Pen(ink,2.4f)){
      if(hang)g.DrawBezier(pen,3,12,2,20,3,28,10,30);
      else if(fall)g.DrawBezier(pen,10,0,18,9,27,10,33,4);
      else g.DrawBezier(pen,7,5,12,14,15,17,23,17);
     }
     float mx=keys[k,0],my=keys[k,1],tx=keys[k,2],ty=keys[k,3];
     using(var joint=new Pen(ink,9f)){
      joint.StartCap=joint.EndCap=LineCap.Round;
      g.DrawLine(joint,hang?0:fall?6:3,hang?9:6,mx,my);
      g.DrawLine(joint,mx,my,mx*.39f+tx*.61f,my*.39f+ty*.61f);
     }
     if(!fall){
      using(var fill=new SolidBrush(Color.FromArgb(249,250,255))){
       if(hang)g.FillPolygon(fill,new PointF[]{new PointF(3,10),new PointF(13,10),new PointF(13,25),new PointF(9,28),new PointF(5,26)});
       else g.FillPolygon(fill,new PointF[]{new PointF(6,3),new PointF(20,4),new PointF(22,15),new PointF(16,13),new PointF(10,8)});
      }
     }
     float a=(float)(Math.Atan2(ty-my,tx-mx)*180/Math.PI-90);
     Twist(g,tx-(tx-mx)*.32f,ty-(ty-my)*.32f,a+16,5.1f,6.7f,true);
     Twist(g,mx,my-1,a+22,10.1f,7.5f,false);
     if(hang){Twist(g,0,10,26,11.3f,7.1f,false);}
     if(fall)Twist(g,7,5,-34,10.8f,6.6f,false);
     else if(!hang)Twist(g,3,7,-17,10.7f,6.4f,false);
    }
    for(int v=-9;v<=6;v++)for(int u=-9;u<=8;u++){
     var c=old.GetPixel(ox+u,oy+v);
     if(c.A>210 && (v<=1 || c.R>c.G+12 || (c.G<65 && v<=4) || (hang && v<=6)))frame.SetPixel(ox+u,oy+v,c);
    }
    for(int y=0;y<208;y++)for(int x=0;x<224;x++){var p=old.GetPixel(x,y);if((Math.Abs(x-ox)>46 || y<oy-17 || y>oy+44 || (Math.Abs(x-ox)<=8 && Math.Abs(y-oy)<=6 && p.R>p.G+19)) && p.ToArgb()!=frame.GetPixel(x,y).ToArgb())throw new Exception("Anchor "+j);}
    using(var g=Graphics.FromImage(page)){g.CompositingMode=CompositingMode.SourceCopy;g.DrawImageUnscaled(frame,X,Y);}
    var pair=new Bitmap(448,228);
    using(var g=Graphics.FromImage(pair)){
     g.Clear(Color.FromArgb(73,93,119));g.DrawImage(orig,new Rectangle(0,0,224,228),448*(k%3),228*(k/3),224,228,GraphicsUnit.Pixel);
     g.DrawImageUnscaled(frame,224,0);g.DrawString(j+"  Hazel 72",new Font("Consolas",10),Brushes.White,292,207);
    }
    pg.DrawImageUnscaled(pair,448*(k%3),228*(k/3));frames.Add(pair);
   }
  }
  int index=0;
  foreach(int k in new[]{0,1,2,3,1,0,4,5,6,7,8,9})frames[k].Save(dir+"/step"+(index++).ToString("00")+".png");
  proof.Save(dir+"/ledge.png");page.Save(target,ImageFormat.Png);
 }
}

