using System;
using System.IO;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Collections.Generic;
class Pack70 {
 static int[] xs={287,698,1101,289,684,1089,278,683,1087,276};
 static int[] ys={67,59,59,266,303,302,507,558,558,765};
 static int[] angles={8,10,10,8,-24,-23,-23,-39,-39,-39};
 static void Main(string[] args){
 string dir=args[0],target=args[1]+"/Birth.png";
 var src=new Bitmap(dir+"/input.png");var cherry=new Bitmap("art/birth70/cherry.png");
 if(src.Width!=1216 || src.Height!=825)throw new Exception("Unexpected grid");
 var orig=new Bitmap("result_show/1.0/birth-69/ledge.png");
 var page=new Bitmap("dist/HazelKnight-1.0.0-test69/BepInEx/plugins/HazelKnight/Birth.png");
 var proof=new Bitmap(1344,912);var close=new Bitmap(960,480);
 var pg=Graphics.FromImage(proof);pg.Clear(Color.FromArgb(73,93,119));
 var cg=Graphics.FromImage(close);cg.Clear(Color.FromArgb(73,93,119));
 cg.InterpolationMode=InterpolationMode.NearestNeighbor;cg.PixelOffsetMode=PixelOffsetMode.Half;
 var font=new Font("Consolas",10);var frames=new List<Bitmap>();
 for(int k=0;k<10;k++){
 int col=k%3,row=k/3,j=k+31;
 int cx=(int)Math.Round((336+448*col)*1216.0/1344),cy=(int)Math.Round((96+228*row)*825.0/912);
 var cell=new Bitmap(160,170);
 var mask=new int[160,170];var q=new Queue<Point>();
 for(int y=0;y<170;y++)for(int x=0;x<160;x++){
 var c=src.GetPixel(cx+x-80,cy+y-85);
 int diff=Math.Max(Math.Abs(c.R-70),Math.Max(Math.Abs(c.G-90),Math.Abs(c.B-116)));
 mask[x,y]=diff;
 }
 for(int y=0;y<170;y++)for(int x=0;x<160;x++){
 if(x!=0 && y!=0 && x!=159 && y!=169)continue;
 q.Enqueue(new Point(x,y));
 }
 while(q.Count>0){
 var p=q.Dequeue();int x=p.X,y=p.Y;
 if(x<0||y<0||x>=160||y>=170||mask[x,y]<0||mask[x,y]>34)continue;
 mask[x,y]=-1;q.Enqueue(new Point(x-1,y));q.Enqueue(new Point(x+1,y));q.Enqueue(new Point(x,y-1));q.Enqueue(new Point(x,y+1));
 }
 for(int y=1;y<169;y++)for(int x=1;x<159;x++){
 if(mask[x,y]<0)continue;
 var c=src.GetPixel(cx+x-80,cy+y-85);
 bool edge=mask[x-1,y]<0||mask[x+1,y]<0||mask[x,y-1]<0||mask[x,y+1]<0;
 if(edge && mask[x,y]<91)c=Color.FromArgb(Math.Min(255,(mask[x,y]-27)*4),11,11,24);
 cell.SetPixel(x,y,c);
 }
 int dx=xs[k]-cx+80,dy=ys[k]-cy+85;
 var decal=new Bitmap(160,170);
 using(var g=Graphics.FromImage(decal)){
 g.InterpolationMode=InterpolationMode.HighQualityBicubic;g.PixelOffsetMode=PixelOffsetMode.Half;
 g.TranslateTransform(dx+.5f,dy+.5f);g.RotateTransform(angles[k]);
 g.DrawImage(cherry,new Rectangle(-7,-7,14,12),439,424,406,380,GraphicsUnit.Pixel);
 }
 var patched=(Bitmap)cell.Clone();
 int changed=0;
 for(int y=dy-8;y<=dy+8;y++)for(int x=dx-8;x<=dx+8;x++){
 var a=cell.GetPixel(x,y);var b=decal.GetPixel(x,y);
 if(a.A<250 || b.A<40)continue;
 int t=b.A;
 patched.SetPixel(x,y,Color.FromArgb(a.A,(a.R*(255-t)+b.R*t)/255,(a.G*(255-t)+b.G*t)/255,(a.B*(255-t)+b.B*t)/255));changed++;
 }
 if(changed<25)throw new Exception("Clip "+j);
 var frame=new Bitmap(224,208);
 using(var g=Graphics.FromImage(frame)){
 g.InterpolationMode=InterpolationMode.HighQualityBicubic;g.PixelOffsetMode=PixelOffsetMode.Half;
 g.DrawImage(patched,new Rectangle(24,2,177,188),0,0,160,170,GraphicsUnit.Pixel);
 }
 int X=4+j%8*232,Y=4+j/8*216;
 using(var g=Graphics.FromImage(page)){g.CompositingMode=CompositingMode.SourceCopy;g.DrawImageUnscaled(frame,X,Y);}
 var pair=new Bitmap(448,228);
 using(var g=Graphics.FromImage(pair)){
 g.Clear(Color.FromArgb(73,93,119));g.DrawImage(orig,new Rectangle(0,0,224,228),448*col,228*row,224,228,GraphicsUnit.Pixel);
 g.DrawImageUnscaled(frame,224,0);g.DrawString(j+"  Hazel 70",font,Brushes.White,292,207);
 }
 pg.DrawImageUnscaled(pair,448*col,228*row);frames.Add(pair);
 for(int side=0;side<2;side++){
 int x=k%5*192,y=k/5*240+side*108;
 cg.DrawImage(side==0?cell:patched,new Rectangle(x,y,192,108),dx-16,dy-9,32,18,GraphicsUnit.Pixel);
 cg.DrawString(j+(side==0?"  Gemini":"  70"),font,Brushes.White,x+3,y+1);
 }
 }
 int index=0;
 foreach(int k in new[]{0,1,2,3,1,0,4,5,6,7,8,9})frames[k].Save(dir+"/step"+(index++).ToString("00")+".png");
 pg.Dispose();cg.Dispose();proof.Save(dir+"/ledge.png");close.Save(dir+"/clips.png");page.Save(target,ImageFormat.Png);
 }
}
