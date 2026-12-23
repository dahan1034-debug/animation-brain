# الملفات الخام — Raw Videos

ضع ملفاتك هنا أو استخدم `studio import`، بصيغ MP4/MOV/MKV/WebM. الملفات الخام خارج Git افتراضيًا بسبب الحجم والحقوق؛ سجلات SHA-256 والمسارات تُحفظ في `01_Channel_Intelligence/` و`05_Micro_Analysis/`.

```bash
.venv/bin/python -m studio_os import /path/to/video.mp4 --id local-001
.venv/bin/python -m studio_os analyze /path/to/video.mp4 --id local-001 --interval 0.5
```

للقناة: لا توجد ملفات فيديو خام محملة حاليًا. الوصول العام متاح عبر أداة الويب، لكن تنزيل yt-dlp المباشر فشل بسبب TLS. لا تُحمّل ملفات خاصة أو Members-only. انظر [سجل الوصول](../01_Channel_Intelligence/ACCESS_LOG.md).
