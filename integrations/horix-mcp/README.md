# HORIX Local MCP 0.1 — تجربة محلية
يعمل مع نسخة سطح المكتب الداعمة لبروتوكول PhotoCraft 0.24.6. استخدم Node.js 22 أو 24 من https://nodejs.org. فك الضغط في مكان ثابت. لا تشغّل الملف بالضغط المزدوج.

## تجهيز HORIX
افتح ملف تجربة. في Preferences → Integrations فعّل Allow Agent Control وحدّد Control Port مثل 7878. تأكد من ظهور agent-connection.json في مجلد الإعدادات. في نسخة ويندوز المحمولة ابحث داخل HORIX-Data بجوار البرنامج. لا تشارك ملف التوكن مع أي شخص.

## تجهيز العميل
من Terminal أو PowerShell داخل مجلد الحزمة شغّل
```
node horix.cjs --config
```
لنسخة محمولة أو مجلد مختلف، مرّر المسار الكامل للمجلد اللي فيه agent-connection.json، مثال
```
node horix.cjs --config "D:\HORIX\HORIX-Data"
```
الأمر يطبع JSON فيه المسارات الفعلية. انسخه لكل عميل. لو عندك سيرفرات تانية، أضف horix داخل mcpServers الموجودة واحتفظ بباقي الإعدادات.

- Claude Desktop → Settings → Developer → Edit Config (claude_desktop_config.json). احفظ واقفل التطبيق بالكامل وافتحه تاني.
- Antigravity → MCP Servers → Manage MCP Servers → View raw config (mcp_config.json). احفظ واعمل Refresh أو أعد تشغيل البرنامج. أسماء القوائم بتختلف حسب الإصدار.

## اختبار كل عميل لوحده
اطلب قراءة أبعاد الملف والطبقات باستخدام horix_get_document. ثم اطلب إنشاء طبقة باسم MCP Test باستخدام horix_create_layer. تأكد من ظهورها، ثم جرّب horix_undo وبعده horix_redo. الأوامر تستهدف المستند النشط والتراجع يشمل التعديلات اليدوية. متبدلش الملفات أثناء التنفيذ. لو الاتصال انقطع افحص الطبقات قبل تكرار الأمر.

المعاينة اختيارية. أضف "HORIX_PREVIEW": "1" داخل env بجوار HORIX_SETTINGS وافصل بينهم بفاصلة ثم أعد تشغيل العميل. horix_get_preview يشارك صورة نافذة HORIX بالكامل. الاتصال بالمحرر محلي، لكن العميل ممكن يبعت نتائج الأدوات لمزوّد النموذج. لإيقاف التحكم عطّل Allow Agent Control.

## Development
Run npm ci then npm test in this directory. The test builds horix.cjs and checks MCP stdio against a simulated loopback server, including rejection of invalid server proofs. Native desktop validation is still pending.
