"""Labelled UI screenshots + work/ui/ui_elements.json. Boxes are x,y,w,h in 256x224 screen pixels."""
import os,json
from PIL import Image,ImageDraw
S='work/emulator/shots/'
E=[("title","attract_en/t.png",[("logo",40,24,176,72,"Mode 7 tiles 1-124, map 22x10 at VRAM word $01A5; title_logo.json"),("menu",94,120,66,32,"already English in the original")]),
("file_select","en5/a.png",[("slot 1",72,103,112,32,"text built in RAM ($7E:F000) with the original 16x16 font; year/month/day signs replaced by dots"),("slot 2",72,143,112,32,"EMPTY: already English"),("slot 3",72,183,112,32,"")]),
("headquarters","hq/a_01right.png",[("h2",71,183,33,14,"button"),("h1",111,183,33,14,"button"),("h0",151,183,33,14,"button")]),
("office_menu","hq/b_01a.png",[("h2",71,167,33,14,"button"),("h4",71,183,33,14,"button"),("h3",111,183,33,14,"button")]),
("records_menu","hq/a_03a.png",[("h0",71,167,33,14,"button"),("h5",71,183,33,14,"button"),("h5+h6 (2)",111,183,33,14,"button, last cell replaced by digit 2"),("h5+h6 (3)",151,183,33,14,"button, last cell replaced by digit 3")]),
("sound_room","sound/t.png",[("logo",80,160,88,40,"BG1 4bpp tiles $10,$26-$2F,$36-$3F,$A9-$C2; sound_logo.json"),("screen titles",20,12,212,24,"already English in the original")])]
def main():
    os.makedirs('work/ui',exist_ok=True); out=[]
    for n,f,b in E:
        im=Image.open(S+f).convert('RGB').resize((1024,896),0); d=ImageDraw.Draw(im); L=[]
        for k,x,y,w,h,t in b:
            d.rectangle((x*4-3,y*4-3,(x+w)*4+3,(y+h)*4+3),outline=(255,255,0),width=2); d.text((x*4,y*4-15),k,fill=(255,255,0)); L.append(dict(id=k,x=x,y=y,width=w,height=h,note=t))
        im.save('work/ui/%s.png'%n); out.append(dict(screen=n,image=n+'.png',elements=L))
    json.dump(dict(units="256x224 screen pixels",button_labels="work/translation/en/ui_buttons.json",screens=out),open('work/ui/ui_elements.json','w'),indent=1)
main()
