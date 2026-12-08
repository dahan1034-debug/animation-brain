# ملاحظات الأدوات (Tool Notes)

> سجل حي للحيل والأوامر. أضف هنا كل ما تتعلمه فعلياً أثناء العمل — لا تكتب ما لم تجربه.

---

## Blender

### إعدادات مهمة قبل البدء
- `Scene Properties → Units`: Metric، Scale = 1.0 (متر واحد = وحدة واحدة).
- `Frame Rate`: 24 (سينمائي) أو 30 (ويب/تسويقي). لا تغيّرها في منتصف المشروع.
- فعّل الإضافات المفيدة: `Node Wrangler`، `LoopTools`، `Auto-Rig Pro` (مدفوع) أو `Rigify` (مدمج).

### حيل التحريك
| الهدف | الطريقة |
|---|---|
| عرض مسار الحركة | `Object Properties → Motion Paths → Calculate` |
| تحويل منحنى لخطي/بيزييه | Graph Editor → `T` |
| مفتاح وضعية كاملة | Pose Mode → `I` (Keyframe Insertion) |
| تأخير طرف | نقل مفاتيحه 2–4 إطارات في Dope Sheet |
| حماية الحجم | Armature → Bone → `Preserve Volume` |
| معاينة سريعة | `Ctrl+Space` لتكبير Viewport + `Viewport Render` |
| رندر إطار واحد | `F12`، وللإطارات المحددة `Ctrl+F12` |

### رندر
- EEVEE: `Render Properties → Sampling` 32–64 للمعاينة، 128+ للنهائي.
- Cycles: `Denoising` مفعل، `Max Bounces` 4–6 لتسريع المشاهد البسيطة.
- التصدير: `FFmpeg Video`، H.264، `Quality: High Quality`، Container MP4.
- رندر تسلسل صور ثم ترميز بـ ffmpeg يعطي مرونة أكبر عند فشل إطار واحد:
  ```bash
  ffmpeg -framerate 24 -i frames/%04d.png -c:v libx264 -pix_fmt yuv420p out.mp4
  ```

### الأخطاء الشائعة
- استيراد GLB بمقياس مختلف: تحقق من `Scale` بعد الاستيراد (`Alt+G`, `Alt+S` أولاً).
- الدوران يبدو "منزلقاً": غالباً بسبب Interpolation خطي في Graph Editor.
- تسريب الضوء (Light leak) في EEVEE: زد `Shadow Bias` أو استخدم Contact Shadows.

---

## Sozai (بحث الأصول)

- البحث بالإنجليزية وبوصف مادي: "wooden crate 1m", "rigged humanoid walk cycle".
- صفّ النتائج بصرياً قبل الاختيار (`sozai__view_assets`).
- سجّل الترخيص فور التنزيل؛ بعض الأصول CC0 وبعضها يحتاج إشارة.
- الأصول من Poly Haven/ambientCG مناسبة للمواد وHDRI، وKenney/Quaternius للشخصيات Low-poly المجهزة.

---

## MCP: blender-mcp-ultra

- يتطلب تشغيل Blender مع الإضافة المستمعة على المنفذ 9876.
- إذا فشل الاتصال: تحقق من أن Blender مفتوح وأن الإضافة مفعّلة، ثم أعد تشغيل الأدوات.
- استخدم أوامر واضحة ومحددة ("أضف مكعباً في (0,0,1) بمقياس 2") بدلاً من الأوامر الغامضة.

---

## Manim / Motion Canvas / Three.js / Remotion

- هذه المهارات المستوردة تعمل على مستوى الكود لا على مستوى الواجهة؛ راجع `SKILL.md` داخل كل مجلد قبل الاستخدام.
- تحقق من الترخيص: `remotion` و`gsap-motion` ليسا مفتوحي المصدر بالكامل (انظر `CREDITS.md`).
- سلاسل الرندر تعتمد على `ffmpeg`؛ تأكد من وجوده: `ffmpeg -version`.

---

## نصائح عامة للوكيل

1. **اختبر صغيراً أولاً:** 24 إطاراً جاهزة أفضل من 300 إطار مكسورة.
2. **احفظ نسخاً:** قبل أي تعديل كبير، `File → Save As` باسم يحتوي التاريخ.
3. **لا تعتمد على الذاكرة:** اقرأ `knowledge/` و`library/asset-index.md` قبل البدء.
4. **سجّل كل حيلة جديدة هنا** بعد أن تنجح، مع التاريخ.

---

## سجل التجارب

| التاريخ | الأداة | ما جُرّب | النتيجة |
|---|---|---|---|
| — | — | — | — |
