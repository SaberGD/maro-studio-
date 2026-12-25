# Maro Studio

**Maro Creative Studio** هي منصة ويب يفتح فيها متدرب أكاديمية صابر جروب أدوات تصميم داخل المتصفح، ومعه **مارو (Maro Assistant)**: مدرب ومساعد تنفيذ يقرأ حالة الملف، يقترح خطة، وينفذ أوامر حقيقية داخل الأداة — بأمان ومن خلال أوامر مسموح بها فقط.

> الحالة: **Sprint 1**: Studio shell + Maro Chat Panel + command protocol + adapter **mock**. التنفيذ على PhotoCraft الحقيقي هو Phase 1/3. التفاصيل في [`docs/sprint-01.md`](docs/sprint-01.md).

## ليه نبدأ بـ PhotoCraft؟

[PhotoCraft](https://github.com/storytold/photocraft) محرر صور مفتوح المصدر (MIT OR Apache-2.0) بيشتغل في المتصفح (WebAssembly)، وكل فعل فيه عبارة عن command من registry واحد (500+ أمر) متاح من CLI وJSON-lines server وMCP. ده بالظبط اللي محتاجينه علشان مارو يتحكم في الأداة. VectorCraft وEffectCraft هييجوا بعد ما تجربة الصور تثبت (Phase 5 و6).

## عيلة HORIX

| البرنامج | الإصدار الأساسي | مجال الاستخدام | مبني على | المكان |
|---|---|---|---|---|
| HORIX | 0.10 | تعديل الصور | PhotoCraft 0.24.6 | [HORIX](apps/sg-ps/README.md) |
| Horix Vectors | 0.9 | الرسم بالفيكتور | VectorCraft 0.27.0 | [Horix Vectors](apps/horix-vectors/README.md) |
| Horix Light | 0.8 | مكتبة الصور وتطوير RAW | LightCraft 0.23.0 | [Horix Light](apps/horix-light/README.md) |
| Horix Layout | 0.8 | تنسيق الصفحات والنشر | DesignCraft 0.23.0 | [Horix Layout](apps/horix-layout/README.md) |
| Horix Video | 0.1 | مونتاج الفيديو | FilmCraft 0.21.1 | [Horix Video](apps/horix-video/README.md) |
| HORIX One | 0.10 | Vector وPixel وLayout وVideo في نافذة واحدة | HORIX وHorix Vectors وHorix Layout وHorix Video | [HORIX One](apps/horix-one/README.md) |
| HORIX Launcher | 1.0.7 | تثبيت برامج HORIX وتحديثها | craft-launcher 0.4.1 | [HORIX Launcher](apps/horix-launcher/README.md) |

كلهم بنفس الطريقة: الكود الأصلي محفوظ في `archive/`، و`rebrand.py` بيغيّر الاسم واللوجو والألوان والروابط وقت البناء. الأدوات المشتركة بين Horix Vectors وHorix Light وHorix Layout في `apps/horix-common/`.

## التشغيل المحلي

المتطلبات: Node.js 20+ (مُجرّب على 22) و npm 10.

```sh
npm install
npm run dev          # API على :8787 + الواجهة على http://localhost:5173
```

افتح http://localhost:5173، ارفع صورة، واكتب لمارو مثلًا:

> اعملي بوست 1080x1350، شيل الخلفية، حط المنتج في النص، وخلي الخلفية بيج، وصدرها png

مارو يرد بخطة ← تضغط «تنفيذ» ← الخطوات تتنفذ على «معاينة Maro» ← التصدير يستنى موافقتك ← الصورة تنزل.

أوامر أخرى:

| الأمر | الوظيفة |
|---|---|
| `npm run dev:api` / `npm run dev:web` | تشغيل جزء واحد |
| `npm test` | اختبارات الـschema والـplanner والـAPI والـadapter |
| `npm run typecheck` | TypeScript لكل الـworkspaces |
| `npm run build` | build للواجهة في `apps/web/dist` |
| `npm run verify` | فحص عدم وجود أسرار في كود المتصفح + typecheck + tests + build |

## Environment variables

| الملف | المحتوى |
|---|---|
| `services/api/.env` (انسخ من `.env.example`) | إعدادات السيرفر فقط: `PORT`، `CORS_ORIGIN`، `MARO_PLANNER`، `AUDIT_LOG_PATH`، `RATE_LIMIT_PER_MINUTE`، ولاحقًا مفاتيح الـLLM |
| `apps/web/.env.local` (انسخ من `.env.example`) | قيم عامة فقط: `VITE_PHOTOCRAFT_URL`. **أي متغير يبدأ بـ `VITE_` بيتشحن للمتصفح — ممنوع تحط فيه أي secret.** |

## هيكل المشروع

```text
apps/web/                 واجهة Studio (Vite + React + TypeScript، RTL)
  src/features/studio/    مساحة العمل، المعاينة، undo، التصدير
  src/features/chat/      Maro Chat Panel وتشغيل الخطة خطوة بخطوة
  src/features/auth/      session id مؤقت (مش auth حقيقي)
services/api/             الـbackend (Express): /api/maro/chat و /api/audit
  src/maro/               Planner interface، rules planner، system prompt للـLLM
  src/security/           rate limit و security headers
  src/audit/              audit log (JSON lines)
packages/tool-protocol/   تعريف الأوامر، الـallowlist، الـvalidation، الـadapters (mock + PhotoCraft map)
packages/shared/          schemas مشتركة بين الواجهة والـAPI
integrations/photocraft/  كل ما يخص PhotoCraft: التشغيل، adapter spec، command map
docs/                     architecture، mvp-scope، security، licensing، sprint-01
scripts/                  dev runner و verify
```

## إضافة tool adapter جديد

1. أضف الـactions الجديدة في `packages/tool-protocol/src/commands/actions.ts` (schema صارم بـ`.strict()`) وفي الـallowlist في `commands/policy.ts` (risk + هل تحتاج موافقة).
2. نفّذ `ToolAdapter` (`inspect()` و `execute()`) في `packages/tool-protocol/src/adapters/` أو في `integrations/<tool>/`.
3. اكتب ترجمة الأوامر لأوامر الأداة الفعلية ووثّقها في `integrations/<tool>/command-map.md`.
4. أضف tests: validation للـparams الغلط، وتنفيذ الـworkflow على الـadapter.
5. علّم المهارة للـplanner (rules أو الـsystem prompt).

## حدود الأمان (مختصر)

- المتصفح **لا** يكلم أي LLM API. كل المفاتيح في السيرفر فقط (`npm run verify` بيفحص ده).
- مارو ينفذ الأوامر الموجودة في الـallowlist فقط، وكل أمر بيعدي على schema validation في السيرفر وتاني في المتصفح قبل التنفيذ.
- `requiresApproval` بتحدده الـpolicy، مش الـLLM: التصدير دايمًا يستنى موافقة الطالب.
- الملفات المرفوعة: حد أقصى للحجم، فحص النوع الحقيقي من أول bytes، PNG/JPG/WebP فقط.
- rate limit لكل session، وaudit log مختصر بدون محتوى حساس.

التفاصيل والفجوات المعروفة في [`docs/security.md`](docs/security.md).

## حالة الترخيص

PhotoCraft وVectorCraft وEffectCraft كلهم **MIT OR Apache-2.0** (تمت المراجعة على commits محددة). علامة ArtCraft التجارية **ليست** مفتوحة المصدر ولا نستخدمها. لا يوجد كود خارجي منسوخ داخل هذا الريبو. التفاصيل والالتزامات في [`docs/licensing.md`](docs/licensing.md).
