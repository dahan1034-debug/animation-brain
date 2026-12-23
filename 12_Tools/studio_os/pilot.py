from __future__ import annotations

import math
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .common import ROOT, ffmpeg_exe, relative, write_json
from .media import contact_sheet, srt
from .voice import narration, soundtrack, write_wav

DURATION = 45.0
FPS = 24
WIDTH, HEIGHT = 1920, 1080
BG = "#080D15"
INK = "#F4F4F1"
MUTED = "#8C9AA9"
RED = "#FF414B"
AMBER = "#FFC857"
CYAN = "#52D6E8"
PANEL = "#111D2B"

SHOTS = [
    {"start":0,"end":3.5,"name":"Hook","heading":["YOU DON'T NEED","A PERFECT START."],"caption":"You don't need a perfect start.","visual":"phone"},
    {"start":3.5,"end":8,"name":"Timer","heading":["MAKE IT","TWO MINUTES."],"caption":"You need a first move small enough to do now.","visual":"timer"},
    {"start":8,"end":15,"name":"Desk","heading":["CLEAR ONE","SMALL THING."],"caption":"Put your phone down. Open the page. Write one line.","visual":"desk"},
    {"start":15,"end":22,"name":"Switch","heading":["THE SWITCH","IS A START."],"caption":"Two minutes is not the whole task. It's the switch.","visual":"switch"},
    {"start":22,"end":30,"name":"Cards","heading":["ONE SMALL","ACTION."],"caption":"When the timer ends, decide: stop, or keep going.","visual":"cards"},
    {"start":30,"end":38,"name":"Momentum","heading":["THEN","ANOTHER."],"caption":"One small action gives the next one somewhere to begin.","visual":"steps"},
    {"start":38,"end":45,"name":"CTA","heading":["START WITH","TWO MINUTES."],"caption":"Pick one thing. Give it two minutes. Start now.","visual":"cta"},
]
VO = [
    {"start":0.35,"end":3.15,"text":"You don't need a perfect start."},
    {"start":3.8,"end":7.65,"text":"You need a first move small enough to do now."},
    {"start":8.4,"end":14.4,"text":"Put your phone down. Open the page. Write one line."},
    {"start":15.3,"end":21.3,"text":"Two minutes is not the whole task. It's the switch."},
    {"start":22.3,"end":29.3,"text":"When the timer ends, decide: stop, or keep going."},
    {"start":30.3,"end":37.2,"text":"One small action gives the next one somewhere to begin."},
    {"start":38.3,"end":44.1,"text":"Pick one thing. Give it two minutes. Start now."},
]


def ease(value: float) -> float:
    value = max(0, min(1, value))
    return 1 - (1 - value) ** 3


def font(path: str, size: int):
    candidate = ROOT / "07_Assets/Fonts" / path
    if candidate.exists():
        return ImageFont.truetype(str(candidate), size)
    fallback = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    return ImageFont.truetype(str(fallback), size) if fallback.exists() else ImageFont.load_default()


def text(draw, position, value, size=42, fill=INK, bold=False, display=False, anchor=None):
    face = font("Anton-Regular.ttf" if display else "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)
    draw.text(position, value, font=face, fill=fill, anchor=anchor, stroke_width=0)


def text_width(value, size, display=False, bold=False):
    face = font("Anton-Regular.ttf" if display else "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)
    return face.getlength(value)


def line(draw, points, fill, width=3):
    draw.line(points, fill=fill, width=width, joint="curve")


def circle(draw, center, radius, fill=None, outline=None, width=3):
    x, y = center
    draw.ellipse((x-radius,y-radius,x+radius,y+radius), fill=fill, outline=outline, width=width)


def rounded(draw, box, radius=22, fill=PANEL, outline=None, width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def arrow(draw, start, end, color=RED, width=8):
    line(draw, [start,end], color, width)
    angle = math.atan2(end[1]-start[1],end[0]-start[0])
    for offset in (-0.55,0.55):
        point=(end[0]-35*math.cos(angle+offset),end[1]-35*math.sin(angle+offset))
        line(draw,[end,point],color,width)


def make_background():
    y, x = np.mgrid[0:HEIGHT,0:WIDTH]
    radius = np.sqrt(((x-WIDTH*0.62)/(WIDTH*0.68))**2 + ((y-HEIGHT*0.50)/(HEIGHT*0.78))**2)
    glow = np.clip(1-radius,0,1) ** 2
    base = np.zeros((HEIGHT,WIDTH,3),dtype=np.uint8)
    base[:,:,0] = (8 + glow*8).astype(np.uint8)
    base[:,:,1] = (13 + glow*15).astype(np.uint8)
    base[:,:,2] = (21 + glow*24).astype(np.uint8)
    rng = np.random.default_rng(42)
    grain = rng.integers(-3,4,(HEIGHT,WIDTH,1),dtype=np.int16)
    base = np.clip(base.astype(np.int16)+grain,0,255).astype(np.uint8)
    image = Image.fromarray(base)
    draw = ImageDraw.Draw(image)
    for gx in range(90,WIDTH,120):
        line(draw,[(gx,110),(gx,HEIGHT-110)],"#101A27",1)
    for gy in range(120,HEIGHT,120):
        line(draw,[(90,gy),(WIDTH-90,gy)],"#101A27",1)
    return image


def phone(draw, x, y, t, alert=True):
    rounded(draw,(x,y,x+245,y+480),42,"#0A111B","#34465B",4)
    rounded(draw,(x+12,y+12,x+233,y+468),32,"#101E2D",None)
    rounded(draw,(x+75,y+24,x+170,y+36),6,"#070C13",None)
    circle(draw,(x+122,y+440),15,None,"#34465B",3)
    line(draw,[(x+35,y+85),(x+207,y+85)],"#263A4E",3)
    line(draw,[(x+35,y+110),(x+175,y+110)],"#263A4E",3)
    if alert:
        pulse = 0.65 + 0.35*math.sin(t*6)
        rounded(draw,(x+28,y+150,x+217,y+235),16,"#202C3C","#53677C",2)
        circle(draw,(x+58,y+192),14,RED,None)
        line(draw,[(x+88,y+180),(x+185,y+180)],"#8999AA",4)
        line(draw,[(x+88,y+202),(x+155,y+202)],"#4F6378",4)
        circle(draw,(x+226,y+96),int(12+7*pulse),RED,None)


def timer(draw, cx, cy, progress, t):
    circle(draw,(cx,cy),225,"#0C1723","#283B50",8)
    draw.arc((cx-225,cy-225,cx+225,cy+225),-90,-90+360*progress,fill=AMBER,width=13)
    for index in range(12):
        angle=math.radians(index*30-90)
        x1=cx+math.cos(angle)*190; y1=cy+math.sin(angle)*190
        x2=cx+math.cos(angle)*205; y2=cy+math.sin(angle)*205
        line(draw,[(x1,y1),(x2,y2)],"#456076",3)
    text(draw,(cx,cy-18),"02:00",100,INK,True,True,"mm")
    text(draw,(cx,cy+82),"START SMALL",24,MUTED,True,False,"mm")
    circle(draw,(cx,cy-225),8,RED,None)


def desk(draw, x, y, p):
    rounded(draw,(x-25,y+260,x+520,y+300),18,"#172638","#344A60",3)
    phone(draw,x+20,y+20,0,False)
    paper_x=x+270; paper_y=y-20
    rounded(draw,(paper_x,paper_y,paper_x+245,paper_y+320),15,"#E8E9E5","#9FAAB3",3)
    line(draw,[(paper_x+35,paper_y+65),(paper_x+205,paper_y+65)],"#28394A",6)
    for i in range(4):
        end=paper_x+45+int((155 if i<3 else 95)*ease((p-i*0.15)*1.6))
        line(draw,[(paper_x+35,paper_y+115+i*42),(end,paper_y+115+i*42)],"#52687D",4)
    if p>0.65:
        line(draw,[(paper_x+200,paper_y+260),(paper_x+225,paper_y+282),(paper_x+265,paper_y+235)],RED,8)


def switch(draw,cx,cy,p):
    rounded(draw,(cx-280,cy-105,cx+280,cy+105),105,"#142333","#385168",5)
    knob=cx-165+330*ease(p)
    circle(draw,(knob,cy),83,RED if p<0.45 else AMBER,None)
    circle(draw,(knob,cy),59,None,"#0A111A",5)
    text(draw,(cx-165,cy),"OFF",24,INK,True,False,"mm")
    text(draw,(cx+165,cy),"ON",24,INK,True,False,"mm")
    line(draw,[(cx-280,cy+155),(cx+280,cy+155)],"#344A60",4)
    line(draw,[(cx-280,cy+155),(cx-280+560*ease(p),cy+155)],AMBER,5)


def cards(draw,x,y,p):
    labels=[("01","OPEN"),("02","WRITE"),("03","REPEAT")]
    for index,(number,label) in enumerate(labels):
        local=ease((p-index*0.22)*2.2)
        yy=y+int((1-local)*60)
        xx=x+index*190
        rounded(draw,(xx,yy,xx+160,yy+230),22,"#142333","#344A60",3)
        text(draw,(xx+22,yy+22),number,42,RED if index==0 else AMBER if index==1 else CYAN,True,True)
        text(draw,(xx+22,yy+160),label,24,INK,True,False)
        if local>0.65:
            line(draw,[(xx+38,yy+120),(xx+61,yy+142),(xx+112,yy+88)],INK,5)


def steps(draw,x,y,p):
    for index in range(3):
        height=100+index*75
        xx=x+index*175
        yy=y-height
        rounded(draw,(xx,yy,xx+140,y+45),15,"#142333","#344A60",3)
        if p>index*0.25:
            rounded(draw,(xx+12,yy+12,xx+128,yy+42),8,RED if index==0 else AMBER if index==1 else CYAN,None)
        text(draw,(xx+70,yy+75),str(index+1),45,INK,True,True,"mm")
    arrow(draw,(x+20,y+110),(x+480,y-185),RED,8)


def scene_image(background, shot, local):
    image=background.copy()
    draw=ImageDraw.Draw(image)
    # A restrained frame and an editorial label make every shot feel part of one system.
    line(draw,[(85,88),(240,88)],RED,5)
    text(draw,(260,65),"FIELD NOTES / 001",22,MUTED,True,False)
    text(draw,(WIDTH-90,65),"45 SEC  •  ORIGINAL PILOT",22,MUTED,True,False,"ra")
    line(draw,[(85,HEIGHT-110),(WIDTH-85,HEIGHT-110)],"#24364A",2)
    p=max(0,min(1,local/(shot["end"]-shot["start"])))
    enter=ease(local/0.42)
    x=115-int((1-enter)*45)
    y=285-int((1-enter)*20)
    text(draw,(x,y),shot["heading"][0],105,INK,True,True)
    text(draw,(x,y+125),shot["heading"][1],105,RED if shot["name"] in {"Hook","CTA"} else INK,True,True)
    if shot["visual"]=="phone":
        phone(draw,1320,265,local)
        arrow(draw,(1210,700),(1320,610),RED,8)
    elif shot["visual"]=="timer":
        timer(draw,1400,535,0.15+0.75*ease(p),local)
    elif shot["visual"]=="desk":
        desk(draw,1130,350,p)
    elif shot["visual"]=="switch":
        switch(draw,1400,535,p)
    elif shot["visual"]=="cards":
        cards(draw,1120,420,p)
    elif shot["visual"]=="steps":
        steps(draw,1130,720,p)
    elif shot["visual"]=="cta":
        timer(draw,1400,535,1,local)
        text(draw,(115,690),"PICK ONE THING. START NOW.",34,AMBER,True,False)
    # Caption strip is separate from the title to preserve readability without audio.
    caption=shot["caption"]
    caption_size=34
    if text_width(caption,caption_size)>WIDTH-260:
        caption_size=29
    text(draw,(115,HEIGHT-175),caption,caption_size,INK,False,False)
    text(draw,(115,HEIGHT-78),"THE TWO-MINUTE SWITCH",20,MUTED,True,False)
    text(draw,(WIDTH-90,HEIGHT-78),"STUDIO OS / PILOT 01",20,MUTED,True,False,"ra")
    return image


def frame_at(time, background):
    shot=next((item for item in SHOTS if item["start"] <= time < item["end"]),SHOTS[-1])
    local=max(0,time-shot["start"])
    image=scene_image(background,shot,local)
    draw=ImageDraw.Draw(image)
    progress=min(1,time/DURATION)
    line(draw,[(85,HEIGHT-110),(85+int((WIDTH-170)*progress),HEIGHT-110)],RED,4)
    text(draw,(WIDTH-90,HEIGHT-145),f"{int(time//60):02d}:{int(time%60):02d} / 00:45",20,MUTED,True,False,"ra")
    # 0.10s deliberate dip at cuts, never a black hold.
    if local<0.10 and shot["start"]>0:
        overlay=Image.new("RGB",image.size,BG)
        image=Image.blend(overlay,image,ease(local/0.10))
    return image


def render(output: Path, width: int = WIDTH, height: int = HEIGHT, fps: int = FPS, voice: bool = True) -> dict:
    output.parent.mkdir(parents=True, exist_ok=True)
    work=output.parent/"work"
    work.mkdir(parents=True,exist_ok=True)
    assets=ROOT/"projects/relentx-pilot/assets"
    assets.mkdir(parents=True,exist_ok=True)
    background=make_background()
    if (width,height)!=(WIDTH,HEIGHT):
        background=background.resize((width,height),Image.Resampling.LANCZOS)
    music=soundtrack(DURATION)
    if voice:
        speech,reports=narration(VO,DURATION)
    else:
        speech=np.zeros_like(music); reports=[]
    mix=music*0.65+speech
    peak=float(np.max(np.abs(mix)))
    if peak>0.95:
        mix*=0.95/peak
    write_wav(assets/"voice.wav",speech)
    write_wav(assets/"music.wav",music)
    write_wav(work/"mix.wav",mix)
    write_json(assets/"vo-timing.json",reports)
    (assets/"captions.srt").write_text(srt(VO),encoding="utf-8")
    command=[ffmpeg_exe(),"-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{width}x{height}","-r",str(fps),"-i","pipe:0","-i",str(work/"mix.wav"),"-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-shortest","-movflags","+faststart","-threads","2",str(output)]
    process=subprocess.Popen(command,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
    contact=[]
    for index in range(int(DURATION*fps)):
        time=index/fps
        frame=frame_at(time,background)
        if (width,height)!=(WIDTH,HEIGHT):
            frame=frame.resize((width,height),Image.Resampling.LANCZOS)
        if index in {int(t*fps) for t in (1,6,12,18,26,34,42)}:
            still=assets/f"frame-{index:04d}.jpg"
            frame.save(still,quality=92)
            contact.append({"time":time,"path":still,"label":next((shot["name"] for shot in SHOTS if shot["start"]<=time<shot["end"]),"CTA")})
        if process.stdin:
            process.stdin.write(frame.tobytes())
    if process.stdin:
        process.stdin.close()
    error=process.stderr.read().decode() if process.stderr else ""
    code=process.wait()
    if code:
        raise RuntimeError(error)
    sheet=ROOT/"projects/relentx-pilot/storyboard/contact-sheet.jpg"
    contact_sheet(contact,sheet,"THE TWO-MINUTE SWITCH / ORIGINAL PILOT / 7 SHOTS",columns=4,rows=2)
    public=ROOT/"03_Frames_ContactSheets/pilot-contact-sheet.jpg"
    public.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(sheet,public)
    return {"output":relative(output),"duration":DURATION,"width":width,"height":height,"fps":fps,"voice":"eSpeak NG en-us (offline review voice)" if voice else "music only","contact_sheet":relative(sheet),"vo_timing":relative(assets/"vo-timing.json")}
