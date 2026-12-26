# HORIX (الـLauncher)

اسمه قدام المستخدم **HORIX** بس، ومحرر الصور جواه اسمه **HORIX Photo**. اسم الملفات والتاجات فاضل `horix-launcher`، لأن النسخ المتثبتة بتحدّث نفسها بيه.

برنامج صغير بيسطّب HORIX One وHORIX وHorix Vectors وHorix Light وHorix Layout، ويفتحهم، ويحدّثهم أول ما ينزل تحديث جديد. مبني على [ArtCraft Launcher](https://github.com/storytold/craft-launcher) المفتوح المصدر (MIT OR Apache-2.0)، الإصدار **0.4.1** (commit `307efcf`)، بنفس طريقة HORIX: `rebrand.py` بيتطبّق على الكود الأصلي وقت البناء.

- صفحة ويب خفيفة بالعربي والإنجليزي، فيها روابط المتصفح وويندوز وماك من ملف الإصدارات: https://horix.si/launcher/
- نسخ الديسكتوب: GitHub Releases بتاج `horix-launcher-v<الإصدار>`.

## إزاي التحديثات بتوصل بسرعة

1. كل برنامج بينزل كـGitHub Release في الريبو ده، والتاج بيبدأ باسمه: `horix-v0.1.57`، و`horix-vectors-v0.1.12`، و`horix-light-v0.1.12`، و`horix-launcher-v1.0.0`. الملفات اسمها بالشكل اللي الـLauncher بيفهمه (`<id>-<version>-<os>-<arch>.<ext>`)، ومعاها `SHA256SUMS.txt`.
2. بعد أي إصدار، `.github/workflows/horix-feed.yml` بيبني ملف التحديثات `release_info.json` (بـ`feed/make_feed.py`) وبيرفعه على https://horix.si/launcher/release_info.json. وبيتكرر كل 6 ساعات.
3. الـLauncher بيقرا الملف ده أول ما يفتح وعلى فترات. لو لقى إصدار أحدث، بيبعت إشعار، ويحدّث البرنامج بضغطة واحدة. ولو الملف مش متاح، بيرجع لـGitHub مباشرة، ومن غير ما يخلط إصدارات البرامج ببعض (بيفرّق بينهم بأول التاج).

إشعارات ويندوز محتاجة هوية متسجلة للبرنامج، من غيرها ويندوز بيتجاهل الإشعار من غير خطأ. البرنامج بيسجلها كل ما يفتح (`native/toast_identity.rs`). وأول مرة يتثبت بيشغّل نفسه مع الجهاز ويفضل جنب الساعة، علشان الإشعار يوصل حتى لو المستخدم مافتحوش. ده بيتقفل من Settings.

## ماك

- الـDMG فيه `HORIX Launcher.app`. الاسم ده فاضل على ماك لأن `HORIX.app` هو محرر الصور، والاتنين بيتثبتوا في Applications.
- البرامج موقّعة ad hoc لسه، فالـLauncher بيتأكد من SHA-256 وسلامة التوقيع وهوية البرنامج وإصداره. لما يبقى فيه Apple Developer ID حط الـteam في `TEAM_ID` (دالة `mac_signature` في `rebrand.py`).
- أي برنامج جديد لازم الـbundle id بتاعه يطابق `bundle_id()` في `rebrand.py`، غير كده مش هيتثبت على ماك.

## رسائل للمستخدمين

`feed/notices.json` فيه `announcements` (أخبار) و`alerts` (تنبيهات مهمة). أي رسالة تتضاف هنا بتظهر جوه الـLauncher عند كل الناس مع التحديث الجاي للملف:

```json
{"announcements": [{"id": "horix-v0.2", "title": "HORIX v0.2 نزل", "body": "19 أداة جديدة وتحديد بالذكاء الاصطناعي", "maybe_web_link": "https://horix.live", "created_at": "2026-10-20T10:00:00Z"}], "alerts": []}
```

## الإصدارات

| البرنامج | رقم الإصدار | بيتنشر لما |
|---|---|---|
| HORIX Launcher | `apps/horix-launcher/VERSION` (1.1.0) | يتغير الرقم ده (`horix-launcher.yml`) |
| HORIX One | `apps/horix-one/VERSION` + رقم البناء | يتغير HORIX أو Vectors أو Layout أو One (`horix-one.yml`) |
| HORIX | `apps/sg-ps/VERSION` + رقم البناء | يشتغل `desktop-sg-ps.yml` |
| Horix Vectors / Light / Layout | `apps/horix-<app>/VERSION` + رقم البناء | يتغير الرقم أو يشتغل `desktop-horix-family.yml` |

## اللي اتغيّر عن الأصل

- الاسم "HORIX Launcher"، والبرنامج `horix-launcher.exe`، وفولدر البيانات، وأيقونة الصقر بشارة فيها 4 مربعات، وشعار HORIX العريض، وألوان HORIX.
- الكتالوج: برامج HORIX الخمسة بدل برامج ArtCraft الـ13.
- ملف التحديثات بتاعنا بدل ArtCraft API.
- الروابط: فيسبوك الأكاديمية، وموقعها، وواتساب.
- صفحات التفاصيل: وصف لكل برنامج من الخمسة، وصور حقيقية منه. الصور في `screenshots/v1/<app>/<key>.jpg` (JPEG مقاس 1200×750)، و`horix-feed.yml` بيرفعها على `horix.si/launcher/screenshots/`. الـLauncher بيحتفظ بالصور اللي نزّلها، فلو صورة اتغيّرت لازم تتحط في فولدر جديد (`v2`) ويتغيّر `SCREENSHOTS_REV`.

## البناء

```sh
apps/horix-launcher/build.sh                    # نسخة الويب: deploy/horix-launcher/horix-launcher-<v>-web.zip
apps/horix-launcher/desktop/package.sh windows  # على ويندوز
apps/horix-launcher/desktop/installer.sh deploy/horix-launcher-desktop/horix-launcher-<v>-windows-x64-portable.zip  # الـinstaller، على Linux
apps/horix-launcher/desktop/package.sh macos    # على ماك
```

## لسه

- الـLauncher فاضل على craft-launcher 0.4.1 بقصد: من 0.6.2 التحديث التلقائي للـLauncher على ويندوز بيطلب توقيع Authenticode، ونسختنا مش موقّعة، فالتحديث كان هيبطّل. لما يبقى فيه شهادة توقيع نطلع لـ0.7.0 (لازم وقتها نشيل `upstream_fixes()` و`AppGroup::Classic` من `rebrand.py`).
- النسخ مش موقّعة (Windows SmartScreen و Gatekeeper في ماك بيحذّروا أول مرة).
- مفيش نسخة Linux لسه، ومفيش MSI لويندوز: التثبيت بـ NSIS (`desktop/installer.nsi`)، والتحديث الذاتي بيستخدم ملف الـPortable.
