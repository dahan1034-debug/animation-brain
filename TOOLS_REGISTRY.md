# سجل الأدوات — TOOLS_REGISTRY

تاريخ الفحص: **2026-12-23**. البيئة: Linux / Python 3.11.2 / GitHub متصل. الإصدارات أدناه من `studio tools` أو الأوامر الفعلية.

| الأداة | الوظيفة | التثبيت | الإصدار | الحالة / البديل |
|---|---|---|---|---|
| Git / gh | مستودع، فرع، GitHub | متاحان مسبقًا | Git 2.39.5 / gh 2.23.0 | GitHub مصادق؛ Remote `dahan1034-debug/animation-brain` |
| Python | تشغيل Studio OS | `python3 -m venv .venv` | 3.11.2 | مثبت ومختبر |
| yt-dlp | تنزيل فيديوهات/ترجمات/بيانات | `pip install yt-dlp==2026.12.12` | 2026.12.12 | مثبت؛ محاولة القناة فشلت TLS؛ بديل: استيراد ملفات المستخدم |
| FFmpeg | استخراج/ترميز/مونتاج/QA | `pip install imageio-ffmpeg==0.8.2` | n9.0.2 (bundled) | مثبت؛ H.264/AAC مختبران في الرندر |
| ffprobe | بيانات الفيديو | `apt install ffmpeg` أو `STUDIO_FFPROBE=/path/ffprobe` | غير مثبت | تنزيل binary من GitHub release فشل EOF؛ بديل PyAV/MediaInfo مثبت |
| PyAV | Probe وقراءة الفيديو | تبعية faster-whisper | 18.1.1 | مثبت؛ يُستخدم كـ probe fallback |
| OpenCV headless | إطارات، حركة، ألوان | `pip install opencv-python-headless==5.1.0.95` | 5.1.0.95 | مثبت؛ أعيد تثبيته بعد تعارض GUI من PySceneDetect |
| NumPy / pandas | قياسات/بيانات | `pip install numpy==2.4.6 pandas==3.1.2` | 2.4.6 / 3.1.2 | مثبتان |
| Pillow | Contact sheets / تصميم 2D | `pip install Pillow==13.0.0` | 13.0.0 | مثبت ومختبر |
| PySceneDetect | كشف المشاهد | `pip install scenedetect==0.7.4` | 0.7.4 | مثبت؛ فحص CLI ناجح، fallback OpenCV موجود |
| RapidOCR ONNX | OCR بديل Tesseract | `pip install rapidocr-onnxruntime==1.4.4` | 1.4.4 | مثبت؛ اختبار `START NOW` بثقة 0.962 |
| pytesseract / Tesseract | OCR | `pip install pytesseract==0.3.13`; binary `apt install tesseract-ocr` | wrapper 0.3.13 / binary غير مثبت | RapidOCR بديل فعّال؛ لا ادعاء أن Tesseract يعمل |
| faster-whisper | تفريغ صوت/طوابع زمنية | `pip install faster-whisper==1.2.1` | 1.2.1 | مثبت؛ نموذج Whisper غير محمّل؛ يلزم ملف محلي أو تنزيل مسموح |
| MediaInfo / pymediainfo | معلومات الوسائط | `pip install pymediainfo==8.0.0` | 8.0.0 | مثبت؛ `can_parse=True` |
| ImageMagick | صور/تحويل | متاح مسبقًا (`convert`) | 6.9.11-60 | مثبت ومتاح |
| Playwright / Chromium | متصفح/أتمتة | `pip install playwright==1.66.1`; `npm install --prefix .arena/browser --no-save @sparticuz/chromium@158.0.1` | 1.66.1 / 158.0.8127.0 | مثبت ومختبر على صفحة محلية؛ تم استخراج `al2023.tar.br` وضبط `LD_LIBRARY_PATH=/tmp/al2023/lib` لتوفير NSS |
| BeautifulSoup / requests | parsing / HTTP | `pip install beautifulsoup4==4.15.0 requests==2.34.2` | 4.15.0 / 2.34.2 | مثبتان؛ أداة الويب وفّرت بيانات القناة |
| eSpeak NG loader | تعليق مراجعة أصلي محلي | `pip install espeakng-loader==0.2.4` | 0.2.4 | مثبت؛ صوت `en-us` محلي، ليس صوت القناة |
| Sozai Search MCP | بحث أصول مجانية | GitHub tag `v0.3.0` (PyPI لم ينشره عند الفحص) | 0.3.0 | مثبت؛ محاولة الفهرس فشلت TLS؛ لا أصول خارجية مستخدمة |
| pytest | اختبارات | `pip install pytest==9.2.0` | 9.2.0 | مثبت؛ الاختبارات موثقة في `12_Tools/tests/` |
| SQLite FTS5 / vector index | بحث دلالي محلي | Python standard library | SQLite مدمج | مثبت؛ BM25 + cosine + synonyms، بلا خدمة خارجية |
| Blender / blender-mcp-ultra | 3D | انظر `SETUP.md` | غير مثبت/غير متصل | غير مطلوب للتجريبي 2D؛ لا ادعاء تنفيذ 3D |
| Vision / LLM / Vector DB خارجي | تحليل بصري/دلالي متقدم | غير متصل | — | لا خدمة مفعلة في هذه الجلسة؛ تحليل بصري يدوي عند توفر الخام |

## سجل التثبيت والمشكلات

- `pip` من PyPI نجح للحزم أعلاه. `opencv-python` GUI الذي جلبه PySceneDetect تطلب `libGL.so.1` غير المتاح؛ تم تثبيت headless مرة ثانية، ثم نجح الاستيراد وCLI.
- `sozai-search-mcp` غير موجود على PyPI عند الفحص؛ تم تثبيته من GitHub tag `v0.3.0` commit `0c3ba97e8dfd172be025e1e322ee774aba6c403d`. تنزيل فهرس الأصول من GitHub release وPoly Haven فشل TLS؛ تم استخدام أصول إجرائية أصلية بدلًا من أصول غير مرخصة.
- تنزيل `ffprobe` من GitHub release فشل EOF على `release-assets.githubusercontent.com`؛ تم استخدام PyAV كبديل فعلي، و`pymediainfo` متاح.
- `yt-dlp` فشل TLS على YouTube؛ أداة الويب وفّرت بيانات ونصوصًا عامة. لا توجد خامات أو أغلفة محلية من القناة.
- `faster-whisper` مثبت لكن نموذج `base.en` غير محمّل؛ لا يُدّعى تفريغ صوتي من ملف القناة. يمكن تمرير `--model /path/to/model` أو `--allow-model-download` في بيئة مسموح بها.
- Chromium binary من npm يعمل بعد استخراج `al2023.tar.br` وضبط `LD_LIBRARY_PATH=/tmp/al2023/lib`؛ اختبار Playwright على صفحة محلية نجح.

## إعادة الإنتاج

راجع [12_Tools/README.md](12_Tools/README.md) و[requirements.txt](12_Tools/requirements.txt). الأوامر لا تتطلب حساب YouTube ولا مفاتيح أو cookies.
