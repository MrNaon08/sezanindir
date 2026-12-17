# Sezan Akademi – İndirme Sayfası ve Android Uygulaması

- `index.html`: indirme sayfası (GitHub Pages).
- `android/`: Android uygulaması (TWA). https://sezanakademi.onrender.com sitesini açar, sitenin bildirimleri uygulama bildirimi olarak gelir.
- `.github/workflows/apk.yml`: `android/` değişince APK'yı derler ve **Releases** bölümüne yükler.

İndirme linki (her zaman en son sürüm):
https://github.com/MrNaon08/sezanindir/releases/latest/download/sezan-akademi.apk

## Kalıcı imza anahtarı
`ANDROID_IMZA_SIFRE` gizli değişkeni (en az 12 karakter) eklenince anahtar bu şifreden
her seferinde aynı şekilde üretilir (`android/imza.py`), yeni sürümler eskisinin üstüne kurulur.
Şifre ve anahtar dosyası asla depoya eklenmez. Şifre değişirse imza da değişir.
