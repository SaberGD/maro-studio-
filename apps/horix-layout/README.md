# Horix Layout

العنوان: https://layout.horix.live/

**Horix Layout** هو برنامج تصميم الصفحات والنشر (بديل InDesign) من عيلة HORIX بتاعة أكاديمية صابر جروب. مبني على [DesignCraft](https://github.com/storytold/designcraft) المفتوح المصدر (MIT OR Apache-2.0)، الإصدار **0.23.0** (tag `v0.23.0`، commit `e5000ff`).

DesignCraft 0.23.0 أعاد بناء الواجهة على إطار Craft المشترك (`storytold/craft-libs`، commit `4b2db88`). الجديد للمستخدم:

- **النص العربي:** مؤلّفين فقرات World-Ready (الحروف بتتوصّل والسطر المختلط بيترتّب صح)، والكشيدة بتمشي على قواعد الاتصال، والـtracking مابقاش يفصل الحروف المتوصلة. زراير اتجاه الفقرة بتظهر لوحدها مع النص العربي، وإعداد **Show Right-to-Left Features** لسه موجود.
- **الكتب والصفحات:** لوحة Book (كتاب من كذا ملف وتصديره PDF)، وAdjust Layout، وتقسيم الـspread لصفحات منفصلة، وأكتر من فهرس محتويات في المستند.
- **الرسم والألوان:** أداة Free Transform، وعجلة ألوان في لوحة Color جنب شريط الطيف، وسحب الألوان من Swatches على العناصر.
- **شكل الواجهة:** Preferences › Interface وقايمة Window › Appearance فيهم ثيمات Craft الفاتحة والغامقة، وثيم **HORIX** هو الافتراضي.

بيعمل spreads وparent pages، وtext frames متوصلة ببعض (threaded)، وparagraph وcharacter styles، وجداول، وtext wrap. بيفتح IDML وملفات InDesign، وبيصدّر PDF (PDF/X-4 وPDF/A-2b) وEPUB وPNG وPowerPoint.

زي باقي العيلة: إحنا مش بنعدّل الكود الأصلي بإيدينا. `rebrand.py` بيتطبّق على نسخة نظيفة من الكود وقت البناء، فالتحديث لأي إصدار جديد من DesignCraft هو إن تحفظ الكود الجديد في `archive/designcraft/` وتشغّل البناء تاني.

## اللي اتغيّر

| الجزء | قبل | بعد |
|---|---|---|
| الاسم (القوايم، About، الرسايل، الترجمات، تبويب المتصفح) | DesignCraft | `Horix Layout` |
| الأيقونة | أيقونة DesignCraft | صقر HORIX ومعاه شارة Horix Red فيها صفحة (`assets/app-icon/`، متولدة بـ`make_icons.py layout`) |
| شعار ArtCraft (About وشاشة البداية) | شعار ArtCraft الأزرق | صقر HORIX بلون Vision Amber |
| الألوان | رمادي محايد ولون أساسي أزرق | Horus Ink وGraphite، واللون الأساسي Vision Amber، والزراير الأساسية Horix Red. من 0.23 الألوان كلها ثيم اسمه HORIX (`theme/horix.json` و`patches/70-horix-theme.diff`) |
| زرار Discord وروابط ArtCraft | Discord والموقع وGitHub | زرار فيسبوك الأكاديمية في About، وفي Help: فيسبوك، وموقع الأكاديمية، وصفحة تحميل الديسكتوب `horix.si`، والتواصل على واتساب. (الزرار اللي كان في الشريط اللي فوق اتشال في 0.23 من البرنامج الأصلي نفسه) |
| Preferences › AI Agents | بيخلّي برامج الذكاء الاصطناعي تتحكم في النافذة، بمفتاح في الإعدادات أو في ArtCraft Launcher | متشال. `--control` و`designcraft-cli` زي ما هم |
| «More ArtCraft apps» في About | تطبيقات ArtCraft | «The HORIX family»: HORIX وHorix Vectors وHorix Light |
| صفحة الويب | «Loading DesignCraft…» | شاشة تحميل HORIX |
| التحديثات | بيدوّر على إصدارات DesignCraft على GitHub ويسطّبها | مفيش تشييك وقت الفتح، و«Check for Updates» بيفتح صفحة التحميل `horix.si` |
| ثيم الواجهة | ArtCraft افتراضي، والاختيار متشارك مع برامج ArtCraft اللي على الجهاز | HORIX هو الافتراضي (واللي كان مختار Dark قبل كده بيفضل على HORIX، وباقي الدرجات بتتحوّل للثيم المقابل ليها)، وباقي الثيمات شغّالة. الاختيار بيتحفظ في فولدر `HORIX/themes` مش فولدر ArtCraft |
| لغة الواجهة | كل الترجمات اللي DesignCraft جاي بيها | قايمة Preferences › Interface Language فيها English وعربي بس، حتى بعد ما 0.23 زوّد العبري والتركي (قرار صابر جروب بتاريخ 2026-11-11: HORIX للعرب والإنجليز). باقي الترجمات فاضلة في الكود من غير ما تظهر |

الترجمات القديمة للعناوين اللي اتغيّرت (اللي كانت بتتكلم عن ArtCraft وDiscord وGitHub) اتشالت، والعربي ليه ترجمة جديدة.

## العربي

- **على الويب:** المتصفح مفيهوش خطوط النظام، فالبناء بيحط Noto Sans Arabic جوه البرنامج من craft-fonts. النسخة اللي DesignCraft 0.23 بيستخدمها فيها Noto Sans Arabic، فبنستخدمها زي ما هي (`CRAFT_FONTS_REF` لو عايز نسخة تانية).
- **الحروف العربية دايمًا بتتكتب بخط فيه الحروف دي.** إعداد «Draw Missing Glyphs from Fallback Fonts» مقفول في المستندات الجديدة زي InDesign، وكان النص العربي بيطلع مربعات بالخط الافتراضي (Source Serif). دلوقتي الحروف العربية بتاخد الخط البديل في كل الأحوال.
- **على الديسكتوب:** بيستخدم خطوط الجهاز العربي.

## البناء

```sh
apps/horix-layout/build.sh                              # الويب: deploy/horix-layout/horix-layout-<v>-web.zip
apps/horix-common/desktop-package.sh layout windows     # ويندوز: horix-layout-<v>-windows-x64-portable.zip
apps/horix-common/desktop-package.sh layout macos       # ماك: horix-layout-<v>-macos-universal.dmg
```

- `build-horix-family.yml` بيبني الويب مع كل تعديل، وعلى الفرع الأساسي بينشره على `layout.horix.live`.
- `desktop-horix-family.yml` بيطلّع release باسم `horix-layout-v<v>` لما `VERSION` يتغيّر، والـLauncher وصفحة الماك على horix.si بيتحدّثوا بعدها.

## الخطوة الجاية

Horix Layout هيبقى الـpersona التالتة في HORIX One (Vector وPixel وLayout)، بنفس طريقة دمج Horix Vectors: البرنامج كمكتبة جوه نافذة HORIX.
