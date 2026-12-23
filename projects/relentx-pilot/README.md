# The Two-Minute Switch — Pilot 01

فيديو تجريبي أصلي 45 ثانية، 1920×1080، 24fps، H.264 + AAC، باللغة الإنجليزية، مع تعليق مراجعة محلي وموسيقى إجرائية. لا يستخدم لقطات أو صوت أو أغلفة القناة ولا يدّعي تطابقًا بصريًا غير مثبت.

## الملفات

- [الفيديو النهائي](renders/final.mp4)
- [Contact Sheet](storyboard/contact-sheet.jpg)
- [الخطة و3 السيناريوهات](plan.md)
- [Storyboard + Editing Sheet](storyboard/shot-list.md)
- [السيناريو والتوقيت](SCENARIOS.md)
- [سكريبت التعليق الصوتي](VO_SCRIPT.md)
- [قائمة الأصول](ASSETS.md)
- [النقد وQA](critique.md)
- [التراخيص](CREDITS.md)
- [مسودة النشر (غير منشورة)](PUBLISH_DRAFT.md)

## إعادة الإنتاج

```bash
.venv/bin/python 12_Tools/studio.py pilot
.venv/bin/python 12_Tools/studio.py qa projects/relentx-pilot/renders/final.mp4 --id relentx-pilot --duration 45 --width 1920 --height 1080 --fps 24
```

## حدود واعتماد

- تعليق eSpeak NG آلي ومخصص للمراجعة؛ يمكن استبداله بصوت يختاره المستخدم.
- لا لقطات حية في هذه النسخة؛ تُضاف لاحقًا فقط بترخيص صريح.
- لا نشر قبل اعتماد المستخدم.
