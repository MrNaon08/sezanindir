# Sezan Akademi – İndirme Sayfası ve Android Uygulaması

- `index.html`: indirme sayfası (GitHub Pages).
- `android/`: Android uygulaması (TWA). https://sezanakademi.onrender.com sitesini açar, sitenin bildirimleri uygulama bildirimi olarak gelir.
- `.github/workflows/apk.yml`: `android/` değişince APK'yı derler ve **Releases** bölümüne yükler.

İndirme linki (her zaman en son sürüm):
https://github.com/MrNaon08/sezanindir/releases/latest/download/sezan-akademi.apk

## Kalıcı imza anahtarı (isteğe bağlı)
`ANDROID_IMZA` (base64 .jks, alias `sezan`) ve `ANDROID_IMZA_SIFRE` gizli değişkenleri
eklenirse her sürüm aynı anahtarla imzalanır ve güncellemeler eski uygulamanın üstüne kurulur.
Anahtar dosyası asla depoya eklenmez.
