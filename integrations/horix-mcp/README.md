# HORIX Connect 0.2.2 · Saber Group

[الدليل التفاعلي](https://horix.si/connect.html) متاح كمان داخل الحزمة في Guide.html.

أداة MCP محلية لبرامج سطح المكتب. بتوفر أدوات للعميل اللي بتستخدمه، ومش محتاجة سيرفر خارجي أو مفتاح API خاص بينا. استخدم نسخة احتياطية من مشروعك أثناء التجربة.

## الإعداد لأول مرة

1. ثبّت Node.js LTS إصدار 22 أو 24 من https://nodejs.org/ وبرامج HORIX اللي محتاجها من https://horix.si/ . فك ضغط حزمة Connect في فولدر ثابت تقدر تكتب فيه.
2. شغّل Setup-Windows.cmd على ويندوز أو Setup-Mac.command على ماك. أو افتح Terminal داخل المجلد ونفّذ `node horix.cjs --setup`.
3. عند كل برنامج اكتب المسار الكامل لملف التشغيل الموثوق أو اسحبه إلى الطرفية ثم Enter. على ماك اختار ملف .app نفسه، وعلى ويندوز ملف .exe الفعلي بعد فك الضغط. سيب السطر فاضي لأي برنامج مش عايز تربطه. photo هو محرر الصور HORIX، وبعده Vectors وMotion وCut. المعاينة اختيارية ومقفولة افتراضيًا.
4. هتلاقي مجلد جديد اسمه بيبدأ بـ settings- فيه ملفين نصيين. اختار الملف المناسب وادمج الجزء الخاص بـ horix مع إعداداتك الحالية. متحذفش إعدادات السيرفرات التانية. لو نقلت البرنامج أو المجلد كرر الإعداد.

| العميل | الربط |
|---|---|
| Claude Desktop | Settings → Developer → Edit Config. انسخ horix من claude-antigravity.json داخل mcpServers في claude_desktop_config.json. |
| Antigravity | MCP Servers → Manage MCP Servers → View raw config. استخدم نفس JSON داخل mcp_config.json ثم Refresh. |
| Codex | انسخ محتوى codex.toml إلى ~/.codex/config.toml أو %USERPROFILE%\.codex\config.toml على ويندوز. لو فيه إعداد قديم باسم horix استبدل قسمه فقط. |

استخدم العميل المحلي على نفس الجهاز. أعد تشغيله بعد الإعداد. اسمح بتشغيل الأداة لما يظهر طلب الموافقة. كل عميل يدير جلسة مستقلة. مش لازم تشغّل سيرفر بإيدك.

## جرّب الأوامر

- «استخدم horix_connect مع photo، واستنى لحد ما أفتح الصورة في النافذة الجديدة». بعد فتحها اختار الطبقة واطلب «اقرأ الطبقات، كرّر طبقة الصورة، وزود السطوع 15 والتباين 10».
- «اتصل بـ vectors، واعمل تصميم 1080×1080. ارسم مستطيل كحلي، فوقه دائرة برتقالية في المنتصف، واكتب SABER بخط 72. خلي كل عنصر قابل للتعديل».
- «اتصل بـ motion، اعمل كومبوزيشن 1920×1080 مدته 5 ثواني، واكتب HORIX وحرّك شفافية النص من صفر عند البداية لـ 100 بعد ثانية».
- «اتصل بـ cut، واستنى لحد ما أفتح مشروع تجريبي. اقرأ السيكوينس، حط ماركر عند ثانية واقطع عند ثانيتين».

احفظ من البرنامج نفسه. التراجع ممكن يرجع آخر تعديل يدوي. لو ظهر حوار داخل البرنامج راجعه واقفله بنفسك قبل أي أمر. بعد انتهاء الجلسة احفظ واقفل النافذة. لما تعيد تشغيل العميل اطلب اتصال جديد. لو حصل timeout راجع حالة المشروع قبل تكرار الأمر.

## Privacy and limitations

Use trusted executables only. The desktop client starts the MCP process over stdio. Connect opens a separate editor session on loopback, checks the listening process and supplies an ephemeral token. No arbitrary shell, file-open, overwrite or deletion tool is exposed. Editor commands change the active project. Your AI client may send document metadata and tool results to its provider. Opting into previews shares the entire editor window including panels. Disable by removing HORIX_PREVIEW from the client configuration and restarting. Remove the horix entry and close the editor to disconnect. The legacy photo-only mode without executable paths uses the existing Preferences agent connection.

Desktop preview for HORIX Photo, Vectors, Motion and Cut. No web tab, One, Light or Layout control. Background removal requires a compatible layer and segmentation support. Smoke tests used corresponding upstream Linux desktop engines. Client menu names may vary. Cut was also tested through the MCP SDK on Windows and Apple Silicon. Client-specific testing in Claude Desktop and Antigravity is pending.

## Development
Run npm ci and npm test here. live.mjs launches real programs and edits test documents, including the active Cut sequence. Only run with disposable profiles and sample media. Set HORIX_PHOTO, HORIX_VECTORS, HORIX_MOTION or HORIX_CUT to trusted absolute binary paths. Set HORIX_PREVIEW=1 to exercise preview capture.
