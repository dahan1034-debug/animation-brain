# أدوات Studio OS

## التثبيت

```bash
python3 -m venv .venv
.venv/bin/pip install -r 12_Tools/requirements.txt
# PySceneDetect pulls GUI OpenCV; restore the headless module in a server environment:
.venv/bin/pip install --force-reinstall --no-deps opencv-python-headless==5.1.0.95
# Optional asset search, pinned from GitHub (not published on PyPI when checked):
.venv/bin/pip install 'git+https://github.com/kanaworksai-hue/sozai-search-mcp.git@v0.3.0'
```

## الأوامر

```bash
.venv/bin/python 12_Tools/studio.py tools
.venv/bin/python 12_Tools/studio.py index
.venv/bin/python 12_Tools/studio.py search 'live action focus'
.venv/bin/python 12_Tools/studio.py plan 'The two-minute switch' --id sample
.venv/bin/python 12_Tools/studio.py decide --scores clarity=5,psychological=5,visual=5,hook=5,retention=4,originality=4,consistency=4
.venv/bin/python 12_Tools/studio.py import /path/video.mp4 --id local-001
.venv/bin/python 12_Tools/studio.py analyze /path/video.mp4 --id local-001 --interval 0.5
.venv/bin/python 12_Tools/studio.py transcribe /path/video.mp4 --id local-001 --model /path/to/whisper-model
.venv/bin/python 12_Tools/studio.py download 'https://www.youtube.com/watch?v=8SCv88yriYs'
.venv/bin/python 12_Tools/studio.py pilot
.venv/bin/python 12_Tools/studio.py qa projects/relentx-pilot/renders/final.mp4 --id relentx-pilot --duration 45 --width 1920 --height 1080 --fps 24
PYTHONPATH=12_Tools .venv/bin/python -m pytest -q 12_Tools/tests
```

- `analyze` يستخرج كل 0.5 ثانية افتراضيًا ويضيف تغيرات المشاهد. الأطر الخام تُستبعد من Git؛ `analysis.json` وContact Sheets تُحفظ. OCR افتراضي كل ثانيتين؛ أوقفه بـ `--no-ocr` أو غيّر `--ocr-every`.
- `transcribe` لا يحمّل نموذجًا تلقائيًا؛ استخدم نموذجًا محليًا أو `--allow-model-download` في بيئة مسموح بها.
- `download` لا يتجاوز حماية YouTube ولا يحاول تنزيل Members-only. فشل TLS مسجّل في `01_Channel_Intelligence/ACCESS_LOG.md`.
- `pilot` ينتج فيديو أصليًا مع تعليق eSpeak NG محلي وموسيقى إجرائية، دون أصول القناة.
- Chromium (اختياري): `npm install --prefix .arena/browser --no-save @sparticuz/chromium@158.0.1` ثم `node --input-type=module -e "import {inflate} from './.arena/browser/node_modules/@sparticuz/chromium/build/index.js'; await inflate('.arena/browser/node_modules/@sparticuz/chromium/bin/al2023.tar.br')"` وضبط `LD_LIBRARY_PATH=/tmp/al2023/lib` عند تشغيل Playwright.
