import os, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
S=2; W=1024*S
def C(h): return tuple(int(h[i:i+2],16) for i in (1,3,5))
def font(n):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"):
        try: return ImageFont.truetype(p,n*S)
        except: pass
    return ImageFont.load_default()
def person(d,cx,skin,shirt,hat,pose):
    d.ellipse([(cx-52)*S,430*S,(cx+52)*S,535*S],fill=C(skin))  # head
    d.polygon([(cx-38)*S,455*S,(cx+38)*S,455*S,cx*S,350*S],fill=C(hat))  # party hat
    d.ellipse([(cx-16)*S,335*S,(cx+16)*S,368*S],fill=C("#ffffff"))
    d.rounded_rectangle([(cx-68)*S,530*S,(cx+68)*S,800*S],45*S,fill=C(shirt))
    if pose=="shush":  # finger to lips, other hand raised frozen
        d.line([(cx+55)*S,600*S,(cx+18)*S,510*S],fill=C(skin),width=30*S)
        d.line([(cx-55)*S,600*S,(cx-105)*S,470*S],fill=C(shirt),width=34*S)
        d.ellipse([(cx-125)*S,435*S,(cx-85)*S,480*S],fill=C(skin))
        d.ellipse([(cx-8)*S,492*S,(cx+16)*S,520*S],fill=C("#8a4b3a"))
    elif pose=="cake":
        d.line([(cx-55)*S,620*S,(cx-120)*S,700*S],fill=C(shirt),width=34*S)
        d.line([(cx+55)*S,620*S,(cx+120)*S,700*S],fill=C(shirt),width=34*S)
    else:  # frozen cheer, mouth open
        d.line([(cx-55)*S,600*S,(cx-115)*S,470*S],fill=C(shirt),width=34*S)
        d.line([(cx+55)*S,600*S,(cx+115)*S,470*S],fill=C(shirt),width=34*S)
        d.ellipse([(cx-18)*S,490*S,(cx+18)*S,530*S],fill=C("#8a4b3a"))
    for ex in (-22,22): d.ellipse([(cx+ex-7)*S,468*S,(cx+ex+7)*S,486*S],fill=C("#2b1c14"))
def main():
    random.seed(11); im=Image.new("RGB",(W,W),C("#fdeeda")); d=ImageDraw.Draw(im,"RGBA")
    d.rectangle([0,780*S,W,W],fill=C("#c98d5f"))
    d.ellipse([120*S,820*S,904*S,990*S],fill=C("#a94f4f"))
    # bunting
    cols=["#e4572e","#f2b544","#2f9e8f","#5b7fd4","#e56aa0"]
    for row,y0 in enumerate((40,120)):
        pts=[(x*S,(y0+55*math.sin(x/1024*math.pi))*S) for x in range(0,1025,32)]
        d.line(pts,fill=C("#7a4a2b"),width=5*S)
        for i,x in enumerate(range(45,1000,85)):
            y=y0+55*math.sin(x/1024*math.pi)
            d.polygon([(x-32)*S,y*S,(x+32)*S,y*S,x*S,(y+72)*S],fill=C(cols[(i+row)%5]))
    # balloons
    for x,y,c in [(95,300,"#e4572e"),(165,235,"#5b7fd4"),(925,285,"#e56aa0"),(855,215,"#2f9e8f")]:
        d.ellipse([(x-58)*S,(y-72)*S,(x+58)*S,(y+72)*S],fill=C(c))
        d.ellipse([(x-35)*S,(y-50)*S,(x-8)*S,(y-12)*S],fill=(255,255,255,110))
        d.line([x*S,(y+78)*S,(x+18)*S,(y+190)*S],fill=C("#7a4a2b"),width=4*S)
    # family flanking, frozen mid-surprise
    person(d,185,"#f2c29b","#5b7fd4","#f2b544","cheer")
    person(d,845,"#c98a5e","#e56aa0","#2f9e8f","shush")
    person(d,320,"#8a5a3b","#2f9e8f","#e4572e","shush")
    person(d,715,"#f2c29b","#f2b544","#5b7fd4","cheer")
    # armchair center
    d.rounded_rectangle([360*S,430*S,665*S,850*S],70*S,fill=C("#7a3b4f"))
    d.rounded_rectangle([395*S,465*S,630*S,800*S],55*S,fill=C("#96506a"))
    d.rounded_rectangle([330*S,640*S,430*S,855*S],45*S,fill=C("#7a3b4f"))
    d.rounded_rectangle([595*S,640*S,695*S,855*S],45*S,fill=C("#7a3b4f"))
    # grandpa asleep: head tilted, white hair/beard, cardigan, slippers
    d.ellipse([430*S,390*S,600*S,570*S],fill=C("#f2c29b"))
    d.arc([425*S,375*S,605*S,545*S],180,360,fill=C("#ffffff"),width=42*S)  # hair
    d.pieslice([445*S,470*S,590*S,640*S],0,180,fill=C("#ffffff"))  # beard
    d.rounded_rectangle([425*S,555*S,605*S,790*S],50*S,fill=C("#4f6f8f"))
    d.polygon([470*S,560*S,560*S,560*S,515*S,680*S],fill=C("#f7e3c3"))
    for ex in (468,545): d.arc([ex*S,465*S,(ex+42)*S,500*S],15,165,fill=C("#5b3a24"),width=7*S)  # closed eyes
    d.ellipse([500*S,500*S,532*S,540*S],fill=C("#e8a87c"))  # nose
    d.ellipse([500*S,545*S,535*S,568*S],fill=C("#8a4b3a"))  # soft snore mouth
    d.polygon([455*S,430*S,520*S,430*S,488*S,345*S],fill=C("#e4572e"))  # crooked party hat
    d.ellipse([472*S,330*S,504*S,362*S],fill=C("#ffffff"))
    d.line([445*S,650*S,520*S,725*S],fill=C("#4f6f8f"),width=42*S)  # folded arms
    d.line([590*S,650*S,515*S,725*S],fill=C("#435f7d"),width=42*S)
    d.rounded_rectangle([440*S,775*S,515*S,845*S],25*S,fill=C("#3d3d5c"))
    d.rounded_rectangle([520*S,775*S,595*S,845*S],25*S,fill=C("#3d3d5c"))
    d.ellipse([425*S,830*S,520*S,875*S],fill=C("#e4572e")); d.ellipse([515*S,830*S,610*S,875*S],fill=C("#e4572e"))
    # Zzz rising
    for x,y,n in [(625,400,54),(680,330,72),(750,240,96)]:
        d.text((x*S,y*S),"Z",font=font(n),fill=C("#5b7fd4"),stroke_width=3*S,stroke_fill=C("#ffffff"))
    # white beard over cardigan so grandpa reads instantly
    d.pieslice([450*S,480*S,585*S,665*S],0,180,fill=C("#ffffff"))
    d.ellipse([500*S,540*S,535*S,565*S],fill=C("#8a4b3a"))
    # cake table front-left, drawn last so candles clear the family
    d.rectangle([70*S,825*S,365*S,855*S],fill=C("#7a4a2b")); d.rectangle([195*S,855*S,240*S,965*S],fill=C("#7a4a2b"))
    d.rounded_rectangle([95*S,725*S,340*S,830*S],22*S,fill=C("#fff3dc"),outline=C("#e56aa0"),width=6*S)
    d.rectangle([95*S,725*S,340*S,765*S],fill=C("#e56aa0"))
    for x in (135,180,225,270):
        d.rectangle([x*S,660*S,(x+14)*S,728*S],fill=C("#5b7fd4"))
        d.ellipse([(x-4)*S,622*S,(x+18)*S,664*S],fill=C("#f2b544"))
    # gift + confetti frozen mid-air
    d.rectangle([735*S,820*S,870*S,945*S],fill=C("#2f9e8f")); d.rectangle([790*S,820*S,815*S,945*S],fill=C("#f2b544"))
    d.rectangle([720*S,795*S,885*S,830*S],fill=C("#268276"))
    for _ in range(90):
        x,y=random.randint(20,1000),random.randint(180,760)
        d.rectangle([x*S,y*S,(x+14)*S,(y+6)*S],fill=C(random.choice(cols)))
    im=im.resize((1024,1024),Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2,percent=80))
    os.makedirs("/output",exist_ok=True); im.save("/output/entry.png",optimize=True)
if __name__=="__main__": main()
