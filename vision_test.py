"""Local synthetic reference test. No external assets."""
from app import *
from PIL import ImageDraw
img=Image.new("RGB",(440,500),"white")
draw=ImageDraw.Draw(img)
draw.rounded_rectangle((85,50,360,450),12,fill="#1643bb")
draw.line((110,50,110,450),fill="navy",width=5)
for y in range(70,440,25):
    draw.rounded_rectangle((72,y,98,y+7),3,fill="#333333")
buf=io.BytesIO()
img.save(buf,"PNG")
print(reference("vision-test",dict(permission=True,image=base64.b64encode(buf.getvalue()).decode())))
