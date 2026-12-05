# Akıllı Masal Fabrikası

Çocukların kendi kahramanını seçip özelliklerini belirlediği, sonra dokunarak ya da sesle
yön verdiği interaktif masal uygulaması.

**Uygulamayı aç:** https://memreunlucan15.github.io/akilli-masal-fabrikasi/

Uygulama **Türkçe** ve **İngilizce** kullanılabilir; dil, ana sayfanın sağ üstündeki TR / EN düğmesiyle değişir.

Telefonda açtıktan sonra tarayıcı menüsünden **Ana ekrana ekle** dersen uygulama gibi
tam ekran açılır.

## İki mod: Masal Fabrikası ve Sesli Mod

Uygulama açılınca baykuş Fısıltı kanat çırpıp uçar (yaklaşık 1 saniye). Ardından yazısız iki büyük düğme çıkar:

- **📖 Masal Fabrikası:** okuyabilen çocuklar için klasik, yazılı ekran.
- **Baykuş (Sesli Mod):** okuma bilmeyen çocuklar için baykuşlu, sesli ekran.

Masal Fabrikası'nda **🔀 Mod seçimi** düğmesi, Sesli Mod'da sol üstteki **🔀** basılı tutulunca açıklamalı mod seçim ekranına dönülür; doğal masal sesi de buradan indirilir.

### Sesli Mod

- Rehber baykuş **Fısıltı** her şeyi sesle anlatır ve sorar: kahraman, isim, süper güç ve dünya.
- Çocuk ya konuşarak cevap verir ya da büyük resimlere dokunur. İlk dokunuş resmin adını söyler, ikinci dokunuş seçer.
- Masal sahne sahne anlatılır; kaydırma ve yazı yoktur. Okuyan çocuklar **Aa** düğmesiyle yazıyı açabilir, okunan kelime vurgulanır.
- Cevap anlaşılmazsa baykuş seçenekleri tek tek sayar, sonra dokunmayı önerir, en sonunda kendisi seçer. Masal hiçbir zaman durmaz.
- Mikrofon yalnızca çocuğun sırası geldiğinde açılır. Ses kaydı saklanmaz.
- Fısıltı'nın sabit cümleleri Türkçe ve İngilizce, aynı doğal yapay sesle önceden seslendirildi (Supertonic 3).
- **Doğal masal sesi:** masal metni de aynı sesle okunabilir. Mod seçim ekranındaki **Doğal sesi indir** düğmesiyle model bir kez indirilir (yaklaşık 111 MB, Wi‑Fi önerilir). Ses telefonun içinde üretilir, metin hiçbir yere gönderilmez. Cihaz sesi okuma hızından yavaş hazırlıyorsa her bölümden önce bir ilerleme çubuğu dolar, yetecek kadar ses hazırlanınca masal kesintisiz okunur. İndirilmezse masalı telefonun kendi sesi okur. Ebeveyn panelinde **Ayarlar → Sesli mod → Masalı okuyan ses** bölümünden sesler arasında geçilebilir ya da indirilen ses silinebilir.
- Ebeveyn panelinde **Ayarlar → Sesli mod** bölümünden yaş ve masal dili seçilebilir.

## Kazanımlar

- **Neden-sonuç:** Her bölüm, çocuğun seçiminin sonucunu "Sen … seçtin. Bu yüzden …" kutusuyla gösterir.
- **Yaratıcı yazarlık:** Kahramanı çocuk kurar; her adımda kendi fikriyle masala yön verebilir.
- **Dil gelişimi:** Her bölümde yeni bir kelime, Türkçe sesli okuma ve sonda anlama soruları.

## Ebeveyn paneli

Ana sayfadaki 👪 düğmesi, yetişkinlere yönelik bir kontrol sorusundan sonra paneli açar.

- **Özet:** son 7 günün masalları, süre, yeni kelimeler, çocuğun kendi fikirleri, bulmaca yıldızları ve öneriler.
- **Masallar:** her masalda çocuğun seçimleri, kendi yazdığı fikirler, bulmaca sonuçları; çocuğa not bırakma.
- **Kelimeler:** masallarda öğrenilen kelimelerin defteri.
- **Birlikte:** birlikte okuma soruları ve "masal tohumu" (bir sonraki masalın konusu, karakterleri, mesajı).
- **Ayarlar:** görünüm (varsayılan aydınlık, isteğe bağlı gece), sesli mod için yaş, kendi fikir kutusu, mikrofon, bulmacalar, kaçınılacak konular, günlük masal sınırı ve masal saati.

**Ebeveynin kendi telefonundan takip:** Çocuğun cihazında Panel → Ayarlar → "Ebeveyn telefonuna bağla" bir kod ve QR üretir. Ebeveyn QR'ı telefon kamerasıyla okutur ya da panelde "Çocuk ekle" deyip kodu girer.
Veriler cihazda AES-GCM ile şifrelenir ve [textdb.dev](https://textdb.dev) üzerinden aktarılır; aracı sunucu içeriği okuyamaz. Ses kaydı paylaşılmaz.
Bu aktarım bir prototip çözümüdür; mağaza sürümünde kendi sunucumuza (ör. Supabase) taşınmalıdır.

## Geliştirme

`index.html` kaynak dosyadır. GitHub Pages sürümünü üretmek için:

```sh
sh build.sh
```

Bu komut `docs/index.html` dosyasını yeniden oluşturur; Pages `docs/` klasöründen yayınlanır.

Baykuşun cümleleri değişirse sesleri yeniden üretmek için (Python ve `pip install supertonic lameenc numpy` gerekir):

```sh
node tools/cumleler.js > tools/cumleler.json
python tools/seslendir.py --ses F2
```

Yalnızca yeni cümleler seslendirilir; kullanılmayan kayıtlar silinir.

Masal anlatımındaki doğal ses modeli `docs/ses/model/` klasöründedir. Supertonic 3 modelinin (OpenRAIL-M lisansı, aynı klasörde) tarayıcı için küçültülmüş halidir. Yeniden üretmek için (`pip install supertonic onnx onnxruntime numpy` gerekir):

```sh
python tools/model_kucult.py
```
