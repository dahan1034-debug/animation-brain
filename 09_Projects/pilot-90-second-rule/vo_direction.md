# VO DIRECTION — PILOT 001 (لكل ثانية)

**المواصفات الملزمة:** ذكر 25–35 · نبرة صدرية (chest) · **160–168 WPM** · جملة 6.5–8 كلمات · هبوط النبرة في نهاية الجمل · تسجيل 48kHz/24bit · نهاية: -14 LUFS / True Peak ≤ -1 dBTP

---

## جدول الأداء

| الوقت | النص | النبرة | السرعة | التأكيد | الوقفة | ملاحظة |
|---|---|---|---|---|---|---|
| 0:00–0:03 | "Your brain quits ninety seconds before you do." | هادئة، باردة، بلا تصعيد | 155 | **quits** · **ninety** | 0.3s بعدها | لا تبدأ بصوت عالٍ — الثقة في الهدوء |
| 0:03–0:08 | "Not when the work gets hard — before it starts." | نفس المستوى | 160 | **before** | 0.25s عند الشرطة | الشرطة = نَفَس، لا توقف كامل |
| 0:08–0:12 | "It sends one small wave of dread, then sits back and waits to see if you obey." | انخفاض طفيف (تهديد) | 165 | **dread** · **obey** | 0.4s بعد "obey" | "obey" تُنطق أبطأ 20% |
| 0:12–0:23 | "That wave is not weakness…" | تفسيرية، هادئة | 160 | **prediction** · **still** | 0.2s بعد "hurt you" | هنا يبدأ Drone |
| 0:23–0:37 | "Today you get one rule…" | وعد واثق، ليس متحمساً | 158 | **Ninety seconds** · **power** | 0.3s قبل "Ninety" | لا ترفع الصوت — اضغط |
| 0:37–1:03 | Step one | تعليمي، مباشر | 165 | **half-life** · **out loud** · **Nine forty-one** | 0.4s قبل "Step one" · 0.3s بعد "9:41" | "Nine forty-one" تُنطق كأنها رقم حقيقي، لا مثالاً |
| 1:03–1:29 | Step two | عملي، أسرع | 168 | **one shoe** · **one file** · **size** | 0.35s قبل "Step two" | كرّر التوازي بنفس الإيقاع |
| 1:29–1:55 | Step three | أبطأ، أثقل | 152 | **mirror** · **identify** · **exit** | **0.5s صمت قبل "Step three"** · 0.4s بعد "at ninety seconds?" | أخفض نغمة عند "in your chest" |
| 1:55–2:22 | Step four | إداري، واثق | 163 | **Log it** · **proof** · **numbers** | 0.35s قبل "Step four" | لا تبتسم في الصوت — جفاف مقصود |
| 2:22–2:50 | Step five | تصعيد عاطفي محسوب | 160 | **identity** · **vote** · **no third option** | 0.3s قبل "There is no third option" · 0.4s بعدها | أعلى نقطة في الأداء — لكن +2dB فقط، لا صراخ |
| 2:50–3:03 | "…it dies today." | هادئة جداً، منخفضة | 150 | **dies** | **0.5s صمت بعدها** | الصمت هنا أقوى من أي موسيقى |
| 3:03–3:15 | "You do not need motivation… Subscribe…" | حازمة، بلا ترجٍّ | 158 | **obey** · **Subscribe** | 0.3s قبل "Subscribe" | لا تشرح، لا تعتذر |

---

## قواعد إلزامية

1. **لا صعود استفهامي** في نهاية أي جملة (عدا السؤال الوحيد في Step 3).
2. **لا تنفّس مسموع** — يُقصّ. التنفس يُسمع فقط إن كان قراراً (بعد "obey").
3. **الصمت المقصود** (إلزامي): 1:29–1:32 (3s) · 2:53–2:54 (0.5s) · نهاية 3:14.
4. **ممنوع** أي تشديد على كلمات حشو (just, really, very).
5. **التحقق الآلي:** بعد التسجيل يُشغَّل `transcript_stats.py` على النص المسموع، ويجب أن تبقى القيم في نطاقات §10.1 من ملف المهارة.

## بدائل الصوت (إن لم يوجد VO بشري)

- توليد آلي بنبرة "cinematic male narration" ثم **معالجة**: EQ (high-pass 80Hz، presence +2dB @3kHz)، Compressor 3:1، De-esser، ثم LUFS normalization إلى -14.
- يُسجَّل في `CREDITS` أن الصوت مولَّد آلياً (شفافية للجمهور والنظام).
