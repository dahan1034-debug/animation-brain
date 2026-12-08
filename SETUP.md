# التثبيت (SETUP)

> خطوات يدوية لمرة واحدة على جهازك. المستودع يعمل بدونها للقراءة والتخطيط، لكن التحريك ثلاثي الأبعاد وبحث الأصول يحتاجان الخادمين.

## المتطلبات الأساسية

| الأداة | الغرض | التثبيت |
|---|---|---|
| **Blender 4.x** | النمذجة والتحريك والرندر | https://www.blender.org/download/ |
| **uv / uvx** | تشغيل خوادم MCP بمعزولية | https://docs.astral.sh/uv/getting-started/installation/ |
| **Python 3.10+** | خادم sozai | https://www.python.org/downloads/ |
| **ffmpeg** | ترميز الفيديو | `winget install ffmpeg` / `brew install ffmpeg` / `sudo apt install ffmpeg` |
| **Node.js 18+** | خيارات npx ومهارات الكود | https://nodejs.org |

تحقق سريع:

```bash
blender --version
uv --version
python --version
ffmpeg -version
node --version
```

---

## 1) blender-mcp-ultra

خادم MCP يمنح الوكيل أكثر من 200 أداة للتحكم في Blender.

### أ. تثبيت الخادم

```bash
# تشغيل عند الطلب دون تثبيت دائم (موصى به)
uvx blender-mcp-ultra

# أو تثبيت دائم
pip install blender-mcp-ultra
# أو
uv tool install blender-mcp-ultra
```

### ب. تثبيت الإضافة داخل Blender

1. نزّل ملف الإضافة `addon.py` من مستودع المشروع (قسم Releases) أو من حزمة PyPI.
2. Blender → `Edit → Preferences → Add-ons → Install...` واختر الملف.
3. فعّل `Interface: Blender MCP` من القائمة.
4. في الـ Viewport اضغط `N` وافتح تبويب **BlenderMCP**، ثم اضغط **Connect to MCP server** (المنفذ الافتراضي 9876).
5. تأكد أن الحالة تصبح Connected.

### ج. التحقق

بعد تشغيل الوكيل، اسأله: "اعرض قائمة أدوات blender-mcp". يجب أن يرى أدوات مثل إنشاء المجسمات، تطبيق المواد، إضافة الكاميرا، والرندر.

**إن فشل الاتصال:**
- Blender مفتوح والإضافة مفعّلة ومتصل بها؟
- المنفذ 9876 غير مستخدم: `lsof -i :9876` (macOS/Linux) أو `netstat -ano | findstr 9876` (Windows).
- جرّب إعادة تشغيل Blender ثم إعادة الاتصال.

---

## 2) sozai-search-mcp

خادم بحث في ~39,000 أصل مجاني (معظمها CC0) من Poly Haven وambientCG وKenney وQuaternius وKayKit وOpen Source Avatars.

### أ. التثبيت

```bash
pip install sozai-search-mcp
# أو بمعزولية:
uv tool install sozai-search-mcp
```

### ب. بناء الفهرس (مرة واحدة، يحتاج إنترنت)

```bash
sozai build
```

ينزّل بيانات الفهرس محلياً. أعد تشغيل الأمر عند الرغبة في تحديث الفهرس.

### ج. التحقق

```bash
sozai --help
python -m sozai_search_mcp --help
```

> إن لم يتوفر الخادم عبر PyPI في بيئتك، استنسخ المستودع من مصدره الرسمي وثبّته عبر `pip install -e .`، ثم حدّث المسار في `.agents/mcp.json`.

---

## 3) ربط الخوادم بالوكيل

الملف `.agents/mcp.json` في المستودع يحتوي:

```json
{
  "mcpServers": {
    "blender-mcp": { "command": "uvx", "args": ["blender-mcp-ultra"] },
    "sozai": { "command": "python", "args": ["-m", "sozai_search_mcp"] }
  }
}
```

- على **Windows** قد تحتاج `"command": "python.exe"` أو مساراً مطلقاً.
- إن كان `uvx` غير موجود في PATH، استخدم `"command": "uv", "args": ["tool", "run", "blender-mcp-ultra"]`.
- بعض العملاء يقرأون إعداد MCP من مسار خاص بهم (مثل `~/.claude/mcp.json`). انسخ نفس الكتلة هناك إن لم يلتقط العميل ملف المستودع.
- خوادم MCP لا تعمل داخل بيئات معزولة بلا Blender محلي؛ شغّل الوكيل على جهازك لهذه الخطوة.

---

## 4) المهارات المستوردة

تم نسخها داخل `.agents/skills/` جاهزة، ولا تحتاج تثبيتاً. إن رغبت في تحديثها من المصدر:

```bash
npx skills add https://github.com/dylantarre/animation-principles --skill universal-fallback
npx skills add Hmzbo/animation-skills -s manim
npx skills add Hmzbo/animation-skills -s threejs
npx skills add Hmzbo/animation-skills -s remotion
```

أو يدوياً:

```bash
python /path/to/animation-skills/scripts/install.py --skill manim --target .agents/skills
```

**تنبيه:** `remotion` بترخيص source-available، و`gsap-motion` بترخيص احتكاري مجاني. راجع `CREDITS.md` قبل الاستخدام التجاري.

---

## 5) بيئة الرندر للـ Manim

```bash
uv venv
uv pip install manim
# اختياري لـ MathTex:
# Windows: MiKTeX — macOS: MacTeX — Linux: texlive-full
```

---

## 6) فحص نهائي

```bash
# 1) الخوادم
uvx blender-mcp-ultra --help
python -m sozai_search_mcp --help

# 2) ffmpeg
ffmpeg -version

# 3) المهارات في مكانها
ls .agents/skills
```

ثم افتح المستودع في الوكيل واسأله:

> "اقرأ AGENTS.md ولخّص لي المراحل السبع لأي مشروع فيديو، ثم أخبرني ما الأدوات المتاحة."

إن أجاب بالمراحل وذكر blender-mcp وsozai، فالتثبيت مكتمل.

---

## استكشاف الأخطاء

| المشكلة | الحل |
|---|---|
| `uvx: command not found` | أعد فتح الطرفية بعد التثبيت، أو استخدم المسار الكامل لـ uv |
| الوكيل لا يرى المهارات | تأكد أن المجلد `.agents/skills/<name>/SKILL.md` موجود وأنك فتحت جذر المستودع نفسه |
| الأدوات لا تظهر رغم وجود mcp.json | أعد تشغيل الوكيل؛ بعض العملاء يحمّلون MCP عند بدء الجلسة فقط |
| sozai يفشل في البحث | شغّل `sozai build` مرة واحدة مع إنترنت متاح |
| Blender Connected ثم انقطع | أغلق Blender وأعد فتحه، ثم أعد Connect من تبويب BlenderMCP |
| الرندر بطيء جداً | استخدم EEVEE + 50% resolution للمعاينات، وCycles للنهائي فقط |
