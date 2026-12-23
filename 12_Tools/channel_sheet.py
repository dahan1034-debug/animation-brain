from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
FONT=ROOT/'07_Assets/Fonts/DejaVuSans.ttf'
BOLD=ROOT/'07_Assets/Fonts/DejaVuSans-Bold.ttf'
DISPLAY=ROOT/'07_Assets/Fonts/Anton-Regular.ttf'
SAMPLES=[
 ('8SCv88yriYs','HARD THINGS','02:42 | 3,723,701 views','Your brain is not your friend.','5 numbered steps; pain / action / identity'),
 ('KFwhPztxRZs','WINTER ARC','07:01 | 121,019 views','Winter is coming.','4 phases; repeated opening; seasonal metaphor'),
 ('9E2SdLD3Kpc','30 HABITS','04:29 | 2,370,457 views','One, wake up 30 minutes earlier.','30 numbered micro-habits; direct opening'),
 ('rdy9QvZ3sl8','80 SECONDS','01:20 | 8,882 views','Give me 80 seconds.','Fear of starting; movement replaces doubt'),
 ('jVjX5D4is7U','BEFORE 2027','03:16 | 15,394 views','Athletes do not start training on match day.','7 items; concrete actions; CTA'),
 ('VbYvhli4hlY','7 UPGRADES','03:45 | 29,276 views','Once you start making money, upgrade these seven things first.','7 items; sponsored segment; CTA'),
]


def font(path,size): return ImageFont.truetype(str(path),size)

def wrap(text,size,width):
    face=font(FONT,size); lines=[]; current=''
    for word in text.split():
        trial=(current+' '+word).strip()
        if face.getlength(trial)>width and current:
            lines.append(current); current=word
        else: current=trial
    if current: lines.append(current)
    return lines


def main():
    canvas=Image.new('RGB',(1600,1040),'#080D15'); d=ImageDraw.Draw(canvas)
    d.text((48,30),'RELENTX / PUBLIC EVIDENCE CONTACT SHEET',font=font(DISPLAY,44),fill='#F4F4F1')
    d.text((48,95),'6 public samples • metadata + transcript text only • NOT VIDEO FRAMES',font=font(BOLD,22),fill='#FF414B')
    d.text((48,130),'No raw footage, actual thumbnails, live-action frames or vertical orientation verified in this environment.',font=font(FONT,18),fill='#8C9AA9')
    data=json.loads((ROOT/'01_Channel_Intelligence/catalog.json').read_text())
    lookup={item['id']:item for item in data['videos']}
    for index,(video_id,label,meta,quote,note) in enumerate(SAMPLES):
        x=48+(index%2)*770; y=180+(index//2)*275
        d.rounded_rectangle((x,y,x+730,y+245),radius=18,fill='#101B29',outline='#2C4056',width=2)
        d.line((x+20,y+20,x+70,y+20),fill='#FF414B',width=5)
        d.text((x+85,y+6),label,font=font(DISPLAY,32),fill='#F4F4F1')
        d.text((x+20,y+57),meta,font=font(BOLD,18),fill='#FFC857')
        d.text((x+20,y+90),video_id,font=font(FONT,15),fill='#52D6E8')
        for i,line in enumerate(wrap('“'+quote+'”',19,680)[:2]): d.text((x+20,y+120+i*24),line,font=font(FONT,19),fill='#F4F4F1')
        d.text((x+20,y+200),note,font=font(FONT,15),fill='#8C9AA9')
    d.text((48,1010),'Source: official RelentX YouTube pages • 2026-12-23 • Reference only / no production reuse',font=font(FONT,15),fill='#8C9AA9')
    output=ROOT/'03_Frames_ContactSheets/channel-evidence-contact-sheet.jpg'; output.parent.mkdir(parents=True,exist_ok=True); canvas.save(output,quality=92)
    print(output)

if __name__=='__main__': main()
