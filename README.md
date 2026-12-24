# animation-brain

**مستودع واحد ينظّم "عقل" وكيل الذكاء الاصطناعي ليصبح مدير رسوم متحركة: دستور + مهارات + مكتبة معرفة + فهرس أصول.**

هذا المستودع ليس مشروع فيديو، بل **البنية التحتية** لكل فيديو. عند فتحه في وكيل برمجة يدعم `AGENTS.md` (Freebuff / Claude Code / OpenCode وغيرها)، يقوم الوكيل بتحميل الدستور والمهارات تلقائياً، ويصبح قادراً على:

- تخطيط مشهد متحرك بمنطق مدير فني (فكرة عاطفية → وضعيات أساسية → توقيت).
- جلب أصول CC0 من مكتبات مفتوحة بدلاً من رسم كل شيء من الصفر.
- التحريك عبر Blender من خلال خادم MCP.
- نقد عمله قبل التسليم وكتابة تقرير نقد إلزامي.

---

## البنية

```
animation-brain/
├── AGENTS.md                 ← دستور الوكيل (يُحمّل تلقائياً من جذر المشروع)
├── README.md                 ← هذا الملف
├── SETUP.md                  ← تثبيت الأدوات اليدوي (Blender MCP + Sozai)
├── CREDITS.md                ← مصادر المهارات المستوردة وتراخيصها
├── .agents/
│   ├── mcp.json              ← تعريف خوادم MCP (blender-mcp, sozai)
│   └── skills/
│       ├── motion-director/  ← توجيه الحركة والسرد (مخصص)
│       ├── asset-pipeline/   ← جلب الأصول وترخيصها (مخصص)
│       ├── shot-critic/      ← النقد الإلزامي بعد التحريك (مخصص)
│       ├── animation-principles/ ← مستورد: مبادئ ديزني الاثنا عشر
│       ├── manim/            ← مستورد: فيديوهات شرح رياضيات/علوم
│       ├── threejs/          ← مستورد: موشن جرافيك ثلاثي الأبعاد على GPU
│       └── remotion/         ← مستورد: فيديو مبني على React
├── knowledge/                ← المكتبة النظرية (4 ملفات)
├── library/asset-index.md    ← فهرس مصادر الأصول وتراخيصها
└── projects/                 ← مشاريعك (كل مشروع في مجلد)
```

---

## البدء السريع

1. **افتح المستودع في وكيل يدعم AGENTS.md.** سيقرأ `AGENTS.md` والمهارات تلقائياً.
2. **ثبّت الأدوات** حسب `SETUP.md` (Blender + إضافة blender-mcp-ultra + sozai-search-mcp).
3. **اطلب فيديو:**
   > "اصنع فيديو 10 ثوانٍ يشرح فكرة أن التمركز حول المستخدم يقلل الاحتكاك. النبرة: هادئة وواثقة."
4. الوكيل سيمر بالمراحل: خطة → أصول → تحريك أولي → نقد → تحسين → تسليم، وكلها موثقة داخل `projects/<name>/`.

---

## ما يميز هذا المستودع

- **الدستور يُفرض، لا يُقترح:** AGENTS.md يحدد تسلسلاً إلزامياً ويمنع التسليم دون تقرير نقد.
- **المعرفة محلية:** الوكيل يقرأ المبادئ من `knowledge/` لا من ذاكرته.
- **الأصول موثقة:** كل أصل له ترخيص مسجّل في `CREDITS.md` الخاص بمشروعه.
- **قابل للتوسع:** أضف مهارة جديدة في `.agents/skills/<name>/SKILL.md`، وفهرس أصول جديد في `library/asset-index.md`.

---

## المهارات المستوردة (المصادر)

| المهارة | المستودع الأصلي | الترخيص | ملاحظة |
|---|---|---|---|
| `animation-principles` | [dylantarre/animation-principles](https://github.com/dylantarre/animation-principles) — مهارة `universal-fallback` | MIT | نُسخت حرفياً كما هي؛ غيّرنا اسم المجلد فقط |
| `manim` | [Hmzbo/animation-skills](https://github.com/Hmzbo/animation-skills) — `skills/oss/manim` | MIT | نسخة كاملة مع المراجع والسكربتات |
| `threejs` | [Hmzbo/animation-skills](https://github.com/Hmzbo/animation-skills) — `skills/oss/threejs` | MIT | نسخة كاملة |
| `remotion` | [Hmzbo/animation-skills](https://github.com/Hmzbo/animation-skills) — `skills/source-available/remotion` | Remotion License (Source-available) | **ليست مفتوحة المصدر بالكامل — راجع الترخيص قبل الاستخدام التجاري** |

**تحذير ترخيص:** `remotion` (و`gsap-motion` في المستودع الأصلي) ليست مفتوحة المصدر بالكامل. للاستخدام الشخصي والتعلم يمكن استخدامها بحرية، وللاستخدام التجاري راجع شروط كل مشروع على صفحته. لم نستورد `gsap-motion` ولا `wgpu-shaders` ولا `motion-canvas` لتقليل سطح الترخيص؛ يمكن إضافتها بنفس الطريقة عند الحاجة.

المراجع الكاملة (روابط، نسخ commits) في [CREDITS.md](CREDITS.md).

---

## كيف يبدو مشروع واحد

```
projects/friction-explainer/
├── plan.md        ← الفكرة العاطفية + 3 وضعيات + التوقيت + Shot List
├── critique.md    ← 3 نقاط قوة + تحسينان مع اقتراح تقني
├── CREDITS.md     ← كل أصل وترخيصه
├── README.md      ← وصف المشروع وإعادة إنتاجه
├── storyboard/
├── assets/
├── scenes/
└── renders/       ← animatic.mp4, blocking.mp4, final.mp4
```

---

## الترخيص والاستخدام

المحتوى المكتوب في هذا المستودع (AGENTS.md، المهارات المخصصة، `knowledge/`، `library/`) متاح للاستخدام والتعديل بحرية مع الإشارة إلى المصدر. المهارات المستوردة تبقى تحت تراخيصها الأصلية كما هو موضح أعلاه وفي `CREDITS.md`.

---

## Studio OS (RelentX / Praximorph) — الطبقة التشغيلية الجديدة

أُضيفت فوق هذا المستودع طبقة إنتاج كاملة لقناة `@officialrelentx`، بهيكل مرقّم `00_Governance` … `15_Experiments_Pilot`:

| ابدأ من | لماذا |
|---|---|
| [`KICKOFF_AR.md`](KICKOFF_AR.md) | الفهم، الخطة على 6 مراحل، العوائق الحقيقية، ما هو مطلوب منك |
| [`00_Governance/CHARTER.md`](00_Governance/CHARTER.md) | الميثاق: ما هوغير قابل للتفاوض (القياس قبل الرأي، وسم الثقة، الحقوق) |
| [`06_Style_Skill/RelentX_Praximorph_Master_Style_Skill.md`](06_Style_Skill/RelentX_Praximorph_Master_Style_Skill.md) | ملف المهارة (v0.1): نظام سردي/صوتي مقاس + نظام بصري بانتظار الإطارات |
| [`01_Channel_Intelligence/`](01_Channel_Intelligence/) | جرد 68 فيديو + بروفايل القناة + أول تحليل مجهري |
| [`TOOLS_REGISTRY.md`](TOOLS_REGISTRY.md) | حالة كل أداة الحقيقية (مثبتة / فاشلة / بديل) |
| `bash 12_Tools/bootstrap.sh` | إعادة تثبيت حزمة الوسائط (ffmpeg من wheel، opencv، numpy، Pillow) |

**كيف تُستخدم أدوات القياس:**

```bash
# فحص جنائي لأي فيديو: مشاهد، إطارات، لوحة ألوان HEX، حركة، contact sheet
python3 12_Tools/scripts/relentx_probe.py path/to/video.mp4 --out out/dir --sample 0.5

# فحص طبقة النص/VO: سرعة الإلقاء، طول الجمل، كثافة المخاطبة، خريطة الإيقاع
python3 12_Tools/scripts/transcript_stats.py transcript.txt --duration 162
```

> **قاعدة هذا المستودع:** كل رقم يُنشر يجب أن يكون له أداة نُفِّذت أو صفحة قُرئت. كل قاعدة في ملف المهارة تحمل وسم `[مقاس]` أو `[مستنتج]` أو `[فرضية]`.
