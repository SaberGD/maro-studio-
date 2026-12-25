# Archive

نسخ احتياطية من الكود المصدري للبرامج المفتوحة المصدر اللي بنعتمد عليها، علشان لو اتمسحت من GitHub يفضل عندنا اللي نقدر نبني منه.

| الملف | المصدر | SHA-256 |
|---|---|---|
| `photocraft/photocraft-source-0.3.0.tar.gz` | `git archive` لـ[storytold/photocraft](https://github.com/storytold/photocraft) عند tag `v0.3.0` | `ca94413309e5f288662994f8a87e43a66030397bcc16de30bc369bd1813e9a0d` |
| `photocraft/photocraft-source-0.9.0.tar.gz` | `git archive` لـ[storytold/photocraft](https://github.com/storytold/photocraft) عند tag `v0.9.0`، أساس HORIX v0.2 | `0d1c431cdb4faa86b6d4faab49adc382211993296ff27fd42fe76c676695685f` |
| `photocraft/photocraft-source-0.24.6.tar.gz` | `git archive` لـ[storytold/photocraft](https://github.com/storytold/photocraft) عند tag `v0.24.6` (commit `3d66f4ef4448acd3ff969884df052d4b8cacf2f7`)، أساس HORIX | `8128606b5b812012b1c5ef80f939b0babe7ef0e5e502f48d268035c64d4437fc` |
| `photocraft/craft-i18n-e56d2624-ar.tar.gz` | الترجمة العربية فقط من [storytold/craft-i18n](https://github.com/storytold/craft-i18n) عند commit `e56d2624` (نقلها PhotoCraft 0.21 لمستودع منفصل)، بتتضمّن في HORIX بدل باقي اللغات (HORIX عربي وإنجليزي بس) | `c20e9c1b9c89edf9ed4216dea0c949e7c515e8309337f355f366bfd05bfc83be` |
| `vectorcraft/vectorcraft-source-0.27.0.tar.gz` | `git archive` لـ[storytold/vectorcraft](https://github.com/storytold/vectorcraft) عند tag `v0.27.0` (commit `afcec8a0331eda50a9f2fd5063b6bf8b846bb099`)، أساس Horix Vectors | `8a2b8f6432fee4a8d039456be7d0ea83f3eb46affcce6c77c67cb87247655383` |
| `lightcraft/lightcraft-source-0.23.0.tar.gz` | `git archive` لـ[storytold/lightcraft](https://github.com/storytold/lightcraft) عند tag `v0.23.0` (commit `4ddea79fae78d10b3d2b86ac108a26fa9ed01581`)، أساس Horix Light | `a2abe8be3a03305e7905a8b4d840c35a5de9812e8035c222ff635970b2c3590f` |
| `designcraft/designcraft-source-0.23.0.tar.gz` | `git archive` لـ[storytold/designcraft](https://github.com/storytold/designcraft) عند tag `v0.23.0` (commit `e5000ffe675b4e0fc1b992e2ae81367c9e4034f3`)، أساس Horix Layout | `8200ac1789b71bb89e2e552e714b4efea28af0e443f97fc63c41d6751b6bfb4e` |
| `filmcraft/filmcraft-source-0.21.1.tar.gz` | `git archive` لـ[storytold/filmcraft](https://github.com/storytold/filmcraft) عند tag `v0.21.1` (commit `b2853f13f27f3bafdaf96666f9c5f121bf98f7df`)، أساس Horix Video | `721cc92780c77f66589a8e7e7c72780935728d0aae0b75782cf99115c5946d4e` |
| `craft-launcher/craft-launcher-source-0.4.1.tar.gz` | `git archive` لـ[storytold/craft-launcher](https://github.com/storytold/craft-launcher) عند commit `307efcf45a080af9643e750d43034eb25540cef8`، أساس HORIX Launcher | `e5224086f0242bd2185bbe57eba441af10e96b69e7fd4a48c7cb365331555b78` |

البناء من الكود (محتاج Rust ≥ 1.95):

```sh
tar -xzf photocraft-source-0.3.0.tar.gz && cd photocraft-0.3.0
rustup target add wasm32-unknown-unknown && cargo install trunk --locked
packaging/web/package.sh     # يطلع dist/photocraft-web-0.3.0.zip
```

الترخيص: MIT OR Apache-2.0 (الملفات جوه الأرشيف). علامات ArtCraft في `docs/brand/` مش مفتوحة المصدر.

النسخ القديمة من VectorCraft (0.11.0 و0.16.0 و0.24.1) وLightCraft (0.8.0 و0.21.1 و0.22.0) وPhotoCraft (0.15.1 و0.23.1) وDesignCraft (0.12.0 و0.20.1 و0.22.0) اتشالت من الفولدر بعد التحديث، ولسه موجودة في تاريخ git (`git log -- archive/`) لو احتجناها.
