# المصادر والتراخيص (Credits)

> كل مهارة مستوردة موثقة هنا بمعرّف النسخة (commit) لضمان إمكانية التتبع والتحديث.

## المهارات المستوردة من مستودعات خارجية

### 1. animation-principles

- **المصدر:** https://github.com/dylantarre/animation-principles
- **النسخة المستوردة:** `83597134ba8ff59838270f94d7ac7282ffa3b54d`
- **المسار الأصلي:** `skills/01-by-domain/universal-fallback/SKILL.md`
- **المسار المحلي:** `.agents/skills/animation-principles/SKILL.md`
- **الترخيص:** MIT (انظر `LICENSE` في المستودع الأصلي)
- **ما فعلناه:** نسخ حرفي للملف واحد إلى واحد، وتغيير اسم المجلد من `universal-fallback` إلى `animation-principles` ليكون واضح الغرض.
- **ملاحظة:** المهارة التي ورد اسمها `universal-tool` في خطة البناء غير موجودة في المستودع الأصلي. أقرب مهارة مطابقة للغرض (تطبيق المبادئ الاثني عشر في أي وسيط أو أداة) هي `universal-fallback`، وهي ما استوردناه. اسم `name:` داخل الملف بقي كما هو من المصدر للحفاظ على التطابق.

### 2. manim

- **المصدر:** https://github.com/Hmzbo/animation-skills
- **النسخة المستوردة:** `42dd41ec0b700999d2d013f19affa3c72333f265`
- **المسار الأصلي:** `skills/oss/manim/`
- **المسار المحلي:** `.agents/skills/manim/`
- **الترخيص:** MIT (منقول مع المهارة في `manim/LICENSE`)

### 3. threejs

- **المصدر:** https://github.com/Hmzbo/animation-skills
- **النسخة المستوردة:** `42dd41ec0b700999d2d013f19affa3c72333f265`
- **المسار الأصلي:** `skills/oss/threejs/`
- **المسار المحلي:** `.agents/skills/threejs/`
- **الترخيص:** MIT (مذكور في `threejs/LICENSE.note`)

### 4. remotion

- **المصدر:** https://github.com/Hmzbo/animation-skills
- **النسخة المستوردة:** `42dd41ec0b700999d2d013f19affa3c72333f265`
- **المسار الأصلي:** `skills/source-available/remotion/`
- **المسار المحلي:** `.agents/skills/remotion/`
- **الترخيص:** **Remotion License (source-available)** — ليست ترخيصاً مفتوح المصدر OSI.
- **تحذير:** يُسمح بالاستخدام الشخصي/التعليمي بحرية، لكن الاستخدام التجاري له شروط حسب حجم الشركة. راجع https://www.remotion.dev/docs/license قبل أي استخدام تجاري، واحتفظ بـ `remotion/LICENSE.note` كما هو.

## مهارات لم تُستورد (وسبب الاستبعاد)

| المهارة | السبب |
|---|---|
| `gsap-motion` (Hmzbo/animation-skills) | ترخيص احتكاري مجاني مع بند عدم منافسة (GSAP Standard License) — يستخدم عند الحاجة بعد قراءة الترخيص |
| `motion-canvas` | مفتوحة المصدر (MIT) ويمكن إضافتها لاحقاً؛ استبعدناها لتقليل السطح دون فقدان قدرة أساسية |
| `wgpu-shaders` | مخصصة لشيدرات Rust GPU — خارج الاحتياج الأساسي |
| باقي مهارات dylantarre/animation-principles (140+) | مجموعة مواضيعية ضخمة؛ استوردنا المهارة العامة فقط. المستودع متاح للرجوع إليه عند الحاجة |

## المهارات المخصصة (من إنشاء هذا المستودع)

| المهارة | الوصف |
|---|---|
| `motion-director` | تخطيط الحركة والسرد: فكرة عاطفية، 3 وضعيات، خط الحركة، التوقيت |
| `asset-pipeline` | جلب أصول CC0 وتوثيق تراخيصها |
| `shot-critic` | نقد إلزامي بعد الحركة الأولية: 3 قوى + تحسينان |

## الأدوات

| الأداة | المصدر | الترخيص |
|---|---|---|
| Blender | https://www.blender.org | GPL |
| blender-mcp-ultra | PyPI | مفتوح المصدر |
| sozai-search-mcp | PyPI | مفتوح المصدر |
| Manim Community | https://www.manim.community | MIT |
| ffmpeg | https://ffmpeg.org | LGPL/GPL |
