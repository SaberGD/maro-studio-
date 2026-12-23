# Horix Vectors

العنوان: https://vectors.horix.live/

**Horix Vectors** هو برنامج الفيكتور (بديل Illustrator) من عيلة HORIX بتاعة أكاديمية صابر جروب. مبني على [VectorCraft](https://github.com/storytold/vectorcraft) المفتوح المصدر (MIT OR Apache-2.0)، الإصدار **0.27.0** (tag `v0.27.0`، commit `afcec8a`).

VectorCraft 0.27.0 أعاد بناء الواجهة على إطار Craft المشترك (`storytold/craft-libs`)، وضاف واجهة عربي كاملة، وحفظ تلقائي في نفس الملف (Preferences، مقفول افتراضيًا)، وPreflight، وRetype، وحافظة مشتركة مع برامج Craft التانية.

**إصلاح مهم:** في 0.24.1 لو فولدر Data Recovery اتوجّه لفولدر فيه حاجات تانية (سطح المكتب مثلًا)، البرنامج كان بيمسح الفولدرات اللي جواه وهو بيفتح. من 0.27 البرنامج بيعلّم الفولدرات اللي هو عملها بس (`.vectorcraft-recovery-area`) ومابيلمسش غيرها.

زي HORIX بالظبط: إحنا مش بنعدّل الكود الأصلي بإيدينا. `rebrand.py` بيتطبّق على نسخة نظيفة من الكود وقت البناء، فالتحديث لأي إصدار جديد من VectorCraft هو إن تحفظ الكود الجديد في `archive/vectorcraft/` وتشغّل البناء تاني.

## اللي اتغيّر

| الجزء | قبل | بعد |
|---|---|---|
| الاسم (القوايم، About، الرسايل، الترجمات، تبويب المتصفح) | VectorCraft | `Horix Vectors` |
| الأيقونة | التنين بتاع VectorCraft | صقر HORIX على Horus Ink، ومعاه شارة Horix Red فيها نقطة Pen بالـHandles بتاعتها (`assets/app-icon/`، متولدة بـ`apps/horix-common/tools/make_icons.py`) |
| الألوان | رمادي أزرق بارد ولون Coral | رمادي Horus Ink وGraphite الدافي، والنص Falcon Ivory، والحالة النشطة Vision Amber `#EA993F`، وزراير الأكشن Horix Red `#D63C32`. أغمق درجة (Dark) هي الافتراضية. ملفات الثيم بتتكتب من `rebrand.py` (`crates/ui-egui/src/theme/horix.json` و`horix-medium.json`) |
| زرار Discord وروابط ArtCraft | Discord والموقع وGitHub | زرار «Saber Group» (فيسبوك الأكاديمية)، وموقع الأكاديمية، وصفحة تحميل الديسكتوب `horix.si`، والتواصل على واتساب |
| التحديثات (الديسكتوب) | البرنامج بيدوّر على إصدارات VectorCraft نفسها ويعرض يركّبها مكانه | مفيش فحص عند الفتح، و`Help › Check for Updates…` بيفتح صفحة تحميل HORIX `horix.si` |
| Preferences › AI Integrations والربط بـArtCraft Launcher | الواجهة بتتربط ببرامج AI | متشال (مستخدمين HORIX معندهمش اللانشر ده) |
| الشاشة الأولى | شاشة البداية بتاعة VectorCraft | HORIX Home |
| اللغات | كل لغات VectorCraft | English والعربية بس |
| صفحة الويب | «Loading VectorCraft…» | شاشة تحميل HORIX: الصقر، واسم البرنامج، وخط Horix Red، و`BY SABER GROUP` |

## اللغة العربية

من 0.27 البرنامج فيه واجهة عربي كاملة من اليمين للشمال، و**العربية** ظاهرة في Preferences › User Interface › Language وفي قايمة البرنامج. الاختيار الافتراضي (Auto) بيمشي على لغة الجهاز أو المتصفح، فاللي جهازه عربي هيفتح له البرنامج عربي أول ما يحدّث. HORIX Home وColour Chords لسه بالإنجليزي في الواجهتين.

## الخطوط

من 0.27 الأصل بينقل الخطوط اللي مع البرنامج لفولدر `fonts/` جنب الملف التنفيذي. إحنا بنبنيها جوه البرنامج (`rebrand.py`، دالة `fonts`، نفس `VECTORCRAFT_EMBED_FONTS=1`)، لأن HORIX Launcher وHORIX One بيوزّعوا الملف التنفيذي لوحده. `apps/horix-common/desktop-package.sh` بيوقف البناء لو الخطوط مش جوه الملف. نسخة الويب بتحمّل خطوطها من `fonts/` في الموقع، و`build.sh` بيوقف لو ناقصة.

الأسماء الداخلية في الكود (`vectorcraft_engine`، `VectorcraftApp`، …) مش بتظهر للمستخدم، فسيبناها زي ما هي عشان التحديثات ما تتكسرش.

## الترخيص

- `LICENSE-MIT` و`LICENSE-APACHE` و`NOTICE` بيتنسخوا مع كل نسخة ويب زي ما هم.
- شاشة About بتقول بوضوح إن البرنامج مبني على برمجيات مفتوحة المصدر.
- علامات ArtCraft التجارية (`docs/brand/`) مش مستخدمة في أي حتة.

## البناء

المتطلبات: Rust ≥ 1.95، والـtarget بتاع wasm، و`trunk`، وPython 3، و`zip`.

```sh
rustup target add wasm32-unknown-unknown
apps/horix-vectors/build.sh        # يطلع deploy/horix-vectors/horix-vectors-<version>-web.zip
```

الـzip فيه فولدر `horix-vectors/`، وده موقع static يشتغل على أي دومين وأي مسار (فيه `.htaccess` لـApache/Hostinger).

`.github/workflows/build-horix-family.yml` بيبني النسخة دي مع Horix Light على GitHub مع أي تعديل، وبيحفظ الـzip كـartifact. وعلى الفرع الافتراضي بينشرها على الدومين بتاعها (`apps/horix-common/deploy-static.sh`، بنفس secret `HOSTINGER_API_TOKEN` بتاع HORIX). أول نشر بيعمل الـsubdomain نفسه على Hostinger (`apps/horix-common/ensure-subdomain.sh`) جوه فولدر في `horix.live`، ويطلب له شهادة SSL.

## التحديث لإصدار جديد

1. `git archive --format=tar.gz --prefix=vectorcraft-<version>/ -o archive/vectorcraft/vectorcraft-source-<version>.tar.gz <tag>` من ريبو VectorCraft.
2. `apps/horix-vectors/build.sh archive/vectorcraft/vectorcraft-source-<version>.tar.gz`.
3. لو `rebrand.py` وقف برسالة `expected text not found`، يبقى الكود الأصلي اتغيّر في المكان ده. عدّل السطر ده بس وشغّل تاني.
