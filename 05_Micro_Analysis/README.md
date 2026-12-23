# التحليل المجهري

- [دفعة الأدلة العامة الأولى](FIRST_BATCH.md) — 6 عينات موثقة من القناة.
- [Contact Sheet للأدلة العامة](../03_Frames_ContactSheets/channel-evidence-contact-sheet.jpg) — **نص وبيانات فقط، ليست إطارات فيديو**.
- [Contact Sheet للتجريبي الأصلي](../03_Frames_ContactSheets/pilot-contact-sheet.jpg) — إطارات فعلية من الإنتاج الأصلي، وليست من القناة.
- [تحليل التجريبي الفعلي](relentx-pilot/analysis.json) — 90 إطارًا عند 0.5 ثانية، 7 مشاهد، 8 Contact Sheets، و9 عينات OCR.
- عند استيراد ملف خام، ينشئ `studio analyze` مجلدًا باسم ID يحتوي `manifest.json` و`analysis.json`، مع قياسات كل 0.5 ثانية، تغيرات مشاهد، ألوان، حركة، OCR وContact Sheets.
- لا تُختلق أزمنة داخل القناة أو لقطات حية أو ألوان مؤكدة من النص العام وحده.
