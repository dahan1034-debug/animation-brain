#!/usr/bin/env python3
import csv
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'01_Channel_Intelligence/catalog.json'
OUTPUT=ROOT/'01_Channel_Intelligence/catalog.csv'


def duration(seconds):
    if seconds is None: return ''
    return f'{seconds//60:02d}:{seconds%60:02d}'


def main():
    data=json.loads(DATA.read_text())
    fields=['id','url','title','duration_seconds','duration_hms','orientation','published','views_label','views_exact','access','thumbnail_url','extracted_files']
    with OUTPUT.open('w',newline='',encoding='utf-8') as handle:
        writer=csv.DictWriter(handle,fieldnames=fields,lineterminator='\n'); writer.writeheader()
        for item in data['videos']:
            transcript=ROOT/'04_Transcripts_Audio/public'/f"{item['id']}.md"
            writer.writerow({'id':item['id'],'url':f"https://www.youtube.com/watch?v={item['id']}",'title':item['title'],'duration_seconds':item.get('duration',''),'duration_hms':duration(item.get('duration')),'orientation':'unknown','published':item.get('published',''),'views_label':item.get('views_label',''),'views_exact':item.get('views_exact',''),'access':item.get('access','public_listing'),'thumbnail_url':f"https://i.ytimg.com/vi/{item['id']}/maxresdefault.jpg" if item.get('thumbnail') else '', 'extracted_files':str(transcript.relative_to(ROOT)) if transcript.exists() else ''})
    print(OUTPUT)

if __name__=='__main__': main()
