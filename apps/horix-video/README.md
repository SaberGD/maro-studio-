# Horix Video

برنامج كمبيوتر لويندوز وماك. نسخة الويب (https://video.horix.live/) لسه منزلتش، وهي آخر خطوة.

**Horix Video** هو برنامج مونتاج الفيديو (بديل Premiere Pro) من عيلة HORIX بتاعة أكاديمية صابر جروب. مبني على [FilmCraft](https://github.com/storytold/filmcraft) المفتوح المصدر (MIT OR Apache-2.0)، الإصدار **0.21.1** (tag `v0.21.1`، commit `b2853f1`).

فيه timeline متعدد المسارات، وشاشتين Source وProgram، ومؤثرات وانتقالات بـkeyframes، وتصحيح ألوان بـscopes، وعناوين، وcaptions، وmulticam، وميكسر صوت. بيفتح H.264 وHEVC وProRes وDNx وVP9 وغيرهم، وبيصدّر H.264 (MP4) وProRes 422 HQ وDNxHR وGIF وصور، وبيتبادل الـtimeline مع البرامج التانية (XML وFCPXML وOTIO وEDL وAAF).

## حالته

FilmCraft نفسه لسه alpha: صفحته بتقول إن المميزات حوالي 86%، والجاهزية للشغل الحقيقي حوالي 56%. اللي يهم المستخدم:

- مابيفتحش ملفات `.prproj` بتاعة Premiere. النقل بـXML أو AAF.
- تصدير H.265 محتاج كارت شاشة بيدعمه، وتصدير AV1 مش موجود.
- ويندوز ولينكس متجرّبين أقل من الماك.
- احتفظ بالملفات الأصلية، وجرّب التصدير قبل ما تعتمد عليه في شغل بميعاد.

## اللي اتغيّر

زي باقي العيلة: إحنا مش بنعدّل الكود الأصلي بإيدينا. `rebrand.py` بيتطبّق على نسخة نظيفة من الكود وقت البناء، وبيقف لو حاجة في الأصل اتغيّرت عن المتوقع.

| الجزء | قبل | بعد |
|---|---|---|
| الاسم (القوايم، About، الرسايل، الترجمة، تبويب المتصفح) | FilmCraft | `Horix Video` |
| الأيقونة | أيقونة FilmCraft | صقر HORIX ومعاه شارة فيها علامة تشغيل على كليبين (`assets/app-icon/`، متولدة بـ`make_icons.py video`) |
| شعار ArtCraft | شعار ArtCraft | كلمة HORIX (`assets/brand/`، متولدة بـ`tools/make_wordmark.py`) |
| الألوان | رمادي ولون أساسي أزرق | درجات HORIX الغامقة، واللون الأساسي Vision Amber بكتابة غامقة على الزراير، وإطارات اللوحات والنوافذ المشتركة بنفس الثيم |
| روابط ArtCraft وDiscord وGitHub | روابطهم | فيسبوك الأكاديمية، وموقعها، و`horix.si`، وواتساب |
| البداية | مشروع تجريبي بيفتح لوحده | Home بتاع HORIX فوق مشروع فاضي، والمشروع التجريبي بزرار. على الويب `?demo` بيفتحه على طول |
| التحديثات | بيدوّر على إصدارات FilmCraft ويسطّبها | مفيش تشييك وقت الفتح، و«Check for Updates» بيفتح `horix.si` |
| لغة الواجهة | لغات كتير من غير عربي | لغة الجهاز، أو English، أو العربية |
| صفحة الويب | شاشة تحميل FilmCraft | شاشة تحميل HORIX |

## العربي

FilmCraft 0.21.1 مفيهوش عربي. الترجمة جاية من مستودع الترجمة بتاعهم (`craft-i18n`، commit `c3e1967`)، ومترجمة آليًا، فعندنا ثلاث ملفات في `i18n/`:

- `ar-upstream.tsv`: ترجمتهم زي ما هي.
- `ar-fixes.tsv`: تصحيحاتنا عليها (مصطلحات المونتاج المستخدمة فعلاً). أي سطر هنا بيغلب اللي فوق.
- `ar-horix.tsv`: الجمل بتاعة HORIX نفسه، والكلمات المشتركة اللي مش في ملفهم (ملف، تحرير، حفظ…) من `common.tsv` بتاعهم بعد المراجعة.

أي جملة مترجمة للغات التانية وملهاش عربي بتوقّف `rebrand.py`، عشان الواجهة متبقاش نص عربي ونص إنجليزي. الواجهة نفسها ترتيبها من الشمال لليمين زي Premiere، والنص العربي جواها متوصّل ومتّجه صح. على الويب الخط Noto Sans Arabic جوه البرنامج، وعلى الديسكتوب بيستخدم خط الجهاز.

## البناء

```sh
apps/horix-video/build.sh                              # الويب: deploy/horix-video/horix-video-<v>-web.zip
apps/horix-common/desktop-package.sh video windows     # ويندوز: horix-video-<v>-windows-x64-portable.zip
apps/horix-common/desktop-package.sh video macos       # ماك: horix-video-<v>-macos-universal.dmg
```

- `build-horix-family.yml` بيبني الويب مع كل تعديل، وعلى الفرع الأساسي بينشره على `video.horix.live`.
- `desktop-horix-family.yml` بيطلّع release باسم `horix-video-v<v>` لما `VERSION` يتغيّر، والـLauncher وصفحة الماك على horix.si بيتحدّثوا بعدها.
- ميزتين مقفولين في البناء زي الأصل: `whisper` (تفريغ الكلام لنص) و`neural-voices`.

## في HORIX One

Horix Video هو مساحة **Video**: على الويب في `video/` جوه الصفحة، وعلى الديسكتوب مكتبة جوه نافذة HORIX (`apps/horix-one/native/patches/video`).
