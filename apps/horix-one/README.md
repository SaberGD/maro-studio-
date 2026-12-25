# HORIX One

**HORIX One** برنامج واحد فيه **Vector** و**Pixel** و**Layout** و**Video**، بديل Illustrator وPhotoshop وInDesign وPremiere مع بعض، بفكرة الـpersonas اللي في Affinity. فوق فيه شريط بتنقل منه بينهم، وزرار بينقل شغلك من واحد للتاني بضغطة.

- الويب: https://one.horix.live/
- الديسكتوب (ويندوز وماك): من HORIX Launcher، أو صفحة الماك على https://horix.si/

## الـpersonas

| Persona | المحرّك | بيعمل إيه |
|---|---|---|
| Vector | Horix Vectors (VectorCraft 0.27.0) | فيكتور، ولوجوهات، ونص عربي |
| Pixel | HORIX (PhotoCraft 0.24.6) | تعديل صور، وتحديد بالـAI (MobileSAM وIS-Net) |
| Layout | Horix Layout (DesignCraft 0.23.0) | صفحات وكتب ومجلات |
| Video | Horix Video (FilmCraft 0.21.1) | مونتاج فيديو (نسخة أولى، راجع `apps/horix-video/README.md`) |

## مصدر واحد للبرامج

HORIX One مش نسخة تانية: بيتبني من نفس سورس ونفس patches بتوع HORIX وHorix Vectors وHorix Layout وHorix Video (`native/prepare.sh` بيشغّل `rebrand.py` بتاع كل واحد زي ما هو). يعني أي تعديل في Vectors مثلاً بيوصل HORIX One لوحده في البناء الجاي، ولما `VERSION` بتاع أي واحد فيهم يتغيّر، HORIX One بيطلّع release جديد كمان من غير ما نعدّل حاجة هنا.

## النسخ من Vector واللزق في Pixel

زي Illustrator وPhotoshop: انسخ أي حاجة في Vector (⌘C)، وروح Pixel والزق (⌘V)، هيسألك **Paste As**: Smart Object (طبقة «Vector Smart Object»)، أو Pixels، أو Path، أو Shape Layer. ده شغال كمان في HORIX لوحده، ومع أي برنامج بينسخ SVG (Illustrator مثلاً)، وعلى الويب (`apps/sg-ps/patches/90-horix-paste-as.diff`).

## نقل الشغل بين الـpersonas

- **Vector ← Pixel («افتح التصميم في Pixel»):**
  - Vector بيصدّر الرسمة SVG، والنص فيها بيتحوّل لأشكال (`outlineText`)، علشان يدخل Pixel بشكله بالظبط من غير ما يحتاج الخط.
  - Pixel بيفتحها كطبقات أشكال تقدر تعدّلها.
- **Pixel ← Vector («افتح الصورة في Vector»):**
  - Pixel بيعمل Quick Export as PNG.
  - الصفحة بتاخد الملف بدل ما يتنزّل (`window.horixOneCapture`)، وVector بيفتحه في مستند جديد.

- **Video ← Pixel (الديسكتوب بس):** الصورة بتتحفظ PNG في فولدر `From HORIX One` جنب المشروع (أو في فولدر بيانات Horix Video لو المشروع لسه ما اتحفظش) وبتدخل المشروع.

## إزاي مبني

- **الويب:**
  - `web/index.html` فيها الشريط، والـpersonas، والنقل بينهم. الشريط وشاشة التحميل بالعربي افتراضيًا، وزر اللغة بيبدّل الواجهة دي للإنجليزي ويحفظ اختيارك.
  - كل persona برنامج كامل في `iframe` على نفس الدومين: `vector/` نسخة Horix Vectors، و`pixel/` نسخة HORIX متبنية على المسار `/pixel/` (`HORIX_PUBLIC_URL`)، و`layout/` نسخة Horix Layout، و`video/` نسخة Horix Video.
  - كل persona بتتحمّل أول مرة تفتحها بس.
  - لتشغيل المساحات كلها بمحرك WebGL افتح `https://one.horix.live/?webgl`.
  - Vector فيه API جاهز (`window.vectorcraft`).
  - Pixel اتضاف له API في `apps/sg-ps/patches/70-horix-one.diff`:
    - `wasmBindings.horix_command(id, params)` بيشغّل أي أمر زي القوايم.
    - `wasmBindings.horix_open(name, bytes)` بيفتح ملف.
- **الديسكتوب (`native/`):** من 0.2 البرنامج native بالكامل.
  - HORIX نفسه هو البرنامج، وHorix Vectors وHorix Layout وHorix Video جواه كمكتبات (libraries)، والأربعة شغالين في نفس النافذة وعلى نفس كارت الشاشة.
  - الشريط اللي فوق (`native/horix_one.rs`) بيبدّل بين الـpersonas، وبيرجّع لكل واحد الخطوط والشكل بتوعه.
  - نقل الشغل بيحصل جوه البرنامج نفسه من غير متصفح:
    - Vector بيصدّر SVG والنص فيه بيتحوّل لأشكال، وPixel بيفتحه كطبقات أشكال.
    - Pixel بيعمل Quick Export as PNG، وVector بيفتحه.
  - القفل: Video بيسأل عن الشغل اللي ما اتحفظش الأول، وبعده Layout وVector وPixel.
  - Video بيستخدم إطار النظام في برنامجه المنفصل، فلما بيظهر هنا الشريط بيشيل زراير النافذة (تصغير وتكبير وقفل) وحروفها. ولما تنقل لمساحة تانية التشغيل بيقف.
  - كل persona ليه إعداداته ومستنداته. على ويندوز البرنامج portable: الإعدادات في `HORIX-Data` و`VectorCraftData` و`data` (Video) جنب البرنامج، فما بيشاركش HORIX العادي.
  - على الماك القوايم جوه النافذة، علشان كل persona يبقى ليه قوايمه.
  - إزاي بيتبني:
    - `native/prepare.sh` بيجهّز سورس HORIX في `pixel/` وHorix Vectors في `vector/` وHorix Layout في `layout/` وHorix Video في `video/`، كل واحد زي ما بيتبني لوحده (rebrand.py وpatches بتاعته).
    - بعدها بيطبّق patches HORIX One: `patches/vector` و`patches/layout` و`patches/video` بيخلّوا Horix Vectors وHorix Layout وHorix Video مكتبات (`horix_one_persona`)، و`patches/pixel` بيخلّي نافذة HORIX تشيلهم، بأسماء HORIX One.
    - و`native/Cargo.lock` فيه dependencies الأربعة مع بعض (egui وwinit نفس النسخة في الأربعة).
    - مكتبة `craft-pdf` ومكتبات الـPDF والرسم البرمجي وegui وwinit متوحّدين في `[patch.crates-io]` (`patches/pixel/70-horix-one-shared-libs.diff`)، على أحدث نسخة من التلاتة (craft-libs `4b2db883` من DesignCraft 0.23.0). باقي craft-libs في Pixel على نسخة PhotoCraft (`56454726`)، من نسخة محلية بيجهّزها `prepare.sh` وعليها `patches/craft-libs` (`pixel_craft_libs.py` شارح السبب)، وVector وLayout على نفس النسخة. وVideo على نسخة FilmCraft (`a4db7995`) زي ما هي، فليه runtime لوحده، و`Gates` في `horix_one.rs` بيمنع المساحات المخفية من قراية الكيبورد والماوس. افحص الـrev والـCargo.lock بعد تحديث أي مساحة.

## البناء

```sh
apps/horix-one/build.sh                    # الويب: deploy/horix-one/horix-one-<v>-web.zip
apps/horix-one/native/package.sh windows   # على ويندوز: horix-one-<v>-windows-x64-portable.zip
apps/horix-one/native/package.sh macos     # على ماك: horix-one-<v>-macos-universal.dmg
apps/horix-one/native/prepare.sh /tmp/one  # السورس بس (تجربة على لينكس: cd /tmp/one/pixel && cargo run -p photocraft)
```

`build.sh` بيبني HORIX وHorix Vectors وHorix Layout وHorix Video بالسكريبتات بتاعتهم. لو عندك نسخ متبنية، استخدمها بـ`HORIX_ONE_PIXEL` و`HORIX_ONE_VECTOR` و`HORIX_ONE_LAYOUT` و`HORIX_ONE_VIDEO`.

`.github/workflows/horix-one.yml` بيعمل التالي:
- **مع أي تعديل:** يبني الويب.
- **على الفرع الأساسي (أو يدوي):** يبني نسختي ويندوز وماك الـnative، ويتأكد إن البرنامج بيفتح ورقم إصداره صح (مش على الفروع التانية، علشان دقايق الـActions).
- **على الفرع الأساسي:** ينشر الويب على `one.horix.live`، والـsubdomain بيتعمل لوحده أول مرة.
- **لما `VERSION` بتاع HORIX One أو HORIX أو Horix Vectors أو Horix Layout أو Horix Video يتغيّر:** يطلّع release باسم `horix-one-v<v>`، وبعدها يحدّث ملف تحديثات الـLauncher وصفحة الماك.

الأيقونة متولدة بـ`apps/horix-common/tools/make_icons.py one apps/horix-one/assets/app-icon`.
