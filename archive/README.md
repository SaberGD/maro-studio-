# Archive

نسخ احتياطية من الكود المصدري للبرامج المفتوحة المصدر اللي بنعتمد عليها، علشان لو اتمسحت من GitHub يفضل عندنا اللي نقدر نبني منه.

| الملف | المصدر | SHA-256 |
|---|---|---|
| `photocraft/photocraft-source-0.3.0.tar.gz` | `git archive` لـ[storytold/photocraft](https://github.com/storytold/photocraft) عند tag `v0.3.0` | `ca94413309e5f288662994f8a87e43a66030397bcc16de30bc369bd1813e9a0d` |
| `photocraft/photocraft-source-0.9.0.tar.gz` | `git archive` لـ[storytold/photocraft](https://github.com/storytold/photocraft) عند tag `v0.9.0`، أساس HORIX v0.2 | `0d1c431cdb4faa86b6d4faab49adc382211993296ff27fd42fe76c676695685f` |
| `photocraft/photocraft-source-0.24.6.tar.gz` | `git archive` لـ[storytold/photocraft](https://github.com/storytold/photocraft) عند tag `v0.24.6` (commit `3d66f4ef4448acd3ff969884df052d4b8cacf2f7`)، أساس HORIX | `8128606b5b812012b1c5ef80f939b0babe7ef0e5e502f48d268035c64d4437fc` |
| `photocraft/craft-i18n-e56d2624-ar.tar.gz` | الترجمة العربية فقط من [storytold/craft-i18n](https://github.com/storytold/craft-i18n) عند commit `e56d2624` (نقلها PhotoCraft 0.21 لمستودع منفصل)، بتتضمّن في HORIX بدل باقي اللغات (HORIX عربي وإنجليزي بس) | `c20e9c1b9c89edf9ed4216dea0c949e7c515e8309337f355f366bfd05bfc83be` |
| `vectorcraft/vectorcraft-source-0.24.1.tar.gz` | `git archive` لـ[storytold/vectorcraft](https://github.com/storytold/vectorcraft) عند tag `v0.24.1` (commit `f4922aa7ac99a4f6d56fc68a83a44945207ec610`)، أساس Horix Vectors | `00cef492f340aa229ea50b6f1bc770d759c063a585add5a46c0751ad3b1058c9` |
| `lightcraft/lightcraft-source-0.23.0.tar.gz` | `git archive` لـ[storytold/lightcraft](https://github.com/storytold/lightcraft) عند tag `v0.23.0` (commit `4ddea79fae78d10b3d2b86ac108a26fa9ed01581`)، أساس Horix Light | `a2abe8be3a03305e7905a8b4d840c35a5de9812e8035c222ff635970b2c3590f` |
| `designcraft/designcraft-source-0.22.0.tar.gz` | `git archive` لـ[storytold/designcraft](https://github.com/storytold/designcraft) عند tag `v0.22.0` (commit `d1cedf0989c950dabd1204e6e343b40510f42feb`)، أساس Horix Layout | `11ed5fc62d13e9fe87344384d01fd44745a8c9d80933f46b877b8530d58749cf` |
| `craft-launcher/craft-launcher-source-0.4.1.tar.gz` | `git archive` لـ[storytold/craft-launcher](https://github.com/storytold/craft-launcher) عند commit `307efcf45a080af9643e750d43034eb25540cef8`، أساس HORIX Launcher | `e5224086f0242bd2185bbe57eba441af10e96b69e7fd4a48c7cb365331555b78` |

البناء من الكود (محتاج Rust ≥ 1.95):

```sh
tar -xzf photocraft-source-0.3.0.tar.gz && cd photocraft-0.3.0
rustup target add wasm32-unknown-unknown && cargo install trunk --locked
packaging/web/package.sh     # يطلع dist/photocraft-web-0.3.0.zip
```

الترخيص: MIT OR Apache-2.0 (الملفات جوه الأرشيف). علامات ArtCraft في `docs/brand/` مش مفتوحة المصدر.

النسخ القديمة من VectorCraft (0.11.0 و0.16.0) وLightCraft (0.8.0 و0.21.1 و0.22.0) وPhotoCraft (0.15.1 و0.23.1) وDesignCraft (0.12.0 و0.20.1) اتشالت من الفولدر بعد التحديث، ولسه موجودة في تاريخ git (`git log -- archive/`) لو احتجناها.
