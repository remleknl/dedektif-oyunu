# Dedektif Oyunu

[![Testler](https://github.com/remleknl/dedektif-oyunu/actions/workflows/tests.yml/badge.svg?branch=dev)](https://github.com/remleknl/dedektif-oyunu/actions/workflows/tests.yml)
[![Kod Kalitesi](https://github.com/remleknl/dedektif-oyunu/actions/workflows/quality.yml/badge.svg?branch=dev)](https://github.com/remleknl/dedektif-oyunu/actions/workflows/quality.yml)
[![Quality Gate](https://sonarcloud.io/api/project_badges/measure?project=remleknl_dedektif-oyunu&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=remleknl_dedektif-oyunu)
[![Maintainability](https://sonarcloud.io/api/project_badges/measure?project=remleknl_dedektif-oyunu&metric=sqale_rating)](https://sonarcloud.io/summary/new_code?id=remleknl_dedektif-oyunu)
[![Security](https://sonarcloud.io/api/project_badges/measure?project=remleknl_dedektif-oyunu&metric=security_rating)](https://sonarcloud.io/summary/new_code?id=remleknl_dedektif-oyunu)
[![Reliability](https://sonarcloud.io/api/project_badges/measure?project=remleknl_dedektif-oyunu&metric=reliability_rating)](https://sonarcloud.io/summary/new_code?id=remleknl_dedektif-oyunu)

Tek kişilik, tarayıcıda oynanan cinayet çözme oyunu. Python + Streamlit + SQLite.

Olay yerini büyüteçle tara, delilleri çantana topla, şüphelileri sorgula ve yalan söyleyenleri doğru
delille köşeye sıkıştır. Emin olduğunda katili suçla, ama tek hakkın var.

## Özellikler

- **3 senaryo, 3 zorluk:** Kolay, Orta ve Zor seviyelerde birbirinden bağımsız vakalar (bkz. [Senaryolar](#senaryolar)).
- **Oyun döngüsü:** Olay yerinde delil toplama, şüpheli sorgusu, ifadeyle delili yüzleştirerek çelişki yakalama,
  dedektif not defteri ve nihai suçlama; oyun sonunda yıldız ve rütbe.
- **Kullanıcı hesapları:** Kayıt/giriş, kaldığın vakadan devam etme veya yeniden başlatma, e-postayla 6 haneli
  kodla şifre sıfırlama.
- **Noir vaka dosyası arayüzü:** Koyu tema, büyüteçli olay yeri sahneleri, SVG şüpheli kartları, görev takip HUD'u,
  ambiyans sesleri.
- **Kendini güncelleyen veritabanı:** Senaryo verisi (`db/seed.sql`) değişince yerel veritabanı açılışta yenilenir;
  kullanıcı hesapları korunur.

## Senaryolar

| Seviye | Vaka | Konu | Oda / Şüpheli / Delil / Yalan | Yönlendirme |
| --- | --- | --- | --- | --- |
| 🟢 Kolay | **Karaca Malikânesi'ndeki Son Tablo** | Fırtına gecesi Selim Karaca çalışma odasında zehirlenmiş halde bulunur; kasadaki değerli broş kayıptır. | 3 / 3 / 6 / 3 | Tam: sıradaki adım ve hangi bölüme gidileceği gösterilir |
| 🟡 Orta | **Son Perde: Kırmızı Kadife** | Tarihi Pera Sahnesi'nde yönetmen Tarık Aksoy, sahnedeki mikrofona dokunduğu anda elektrik akımına kapılarak ölür. | 4 / 4 / 8 / 5 | Aşama: yalnızca hangi aşamada olduğun söylenir |
| 🔴 Zor | **Apeiron'un Nefesi** | 1889 Londra'sı: antikacı Sir Alistair Croft, içeriden kilitli bodrum odasında yara izi olmadan boğulmuş bulunur. | 4 / 4 / 10 / 5 | Yok: tamamen kendi başınasın |

## Nasıl Oynanır

1. **Giriş yap ve vakayı seç.** Profil oluştur, açılış ekranındaki vitrinden bir senaryo seç ve *Oyunu Başlat*'a bas.
   Vaka brifingini okuyup soruşturmaya başla. Daha önce başladığın bir vakaya *Kaldığın Yerden Devam Et* ile dönebilirsin.
2. **🔎 Olay Yeri:** Üstteki kartlardan mekânlar arasında gez. Sahnedeki **sarı büyüteçlere** tıkla, delili incele ve
   *Çantaya Koy*. Toplanan deliller yeşil ✓ olur ve aşağıdaki dedektif çantasında görünür.
3. **🗣️ Sorgu Odası:** Bir şüpheli seç ve ifadelerini oku. Yalan olduğunu düşündüğün ifadenin altından çantandaki bir
   delili seçip **⚡ Delili Sun**'a bas.
   - Delil ifadeyle çelişiyorsa yalan yakalanır, ifadeye **YALAN!** damgası vurulur.
   - Şüpheli köşeye sıkışınca **yeni bir ifade** verebilir. Bu ifadeler delil toplanınca değil, ilgili yalan
     çürütülünce açılır.
   - Delil çelişmiyorsa şüpheli alay eder; bu deneme oyun sonunda "boşa giden delil" olarak sayılır.
4. **📓 Not Defteri:** Topladığın delilleri (tür, mekân ve anahtar ipucu rozetleriyle) ve yakaladığın çelişkileri gözden geçir.
5. **⚖️ Suçlama:** Katil olduğunu düşündüğün şüpheliyi seç. **Tek hakkın var:** yanlış kişiyi suçlarsan vaka kaybedilir.
6. **Oyun sonu:** Vaka raporu, toplanan delil ve yakalanan yalan sayıları, yıldızlar ve rütben gösterilir.

**Puanlama**

| Koşul | Yıldız |
| --- | --- |
| Doğru kişiyi suçlamak | ⭐ |
| Tüm yalanları yakalamak | +⭐ |
| Tüm delilleri toplamak | +⭐ |
| Yanlış kişiyi suçlamak | 0 |

Rütbeler: 3 yıldız **BAŞKOMİSER**, 2 yıldız **KOMİSER**, 1 yıldız **DEDEKTİF**, 0 yıldız **ÇAYLAK**.

Üstteki HUD toplanan delil ve yakalanan çelişki sayısını, görev satırı da sıradaki adımı gösterir. Kolay ve Orta
seviyede parlayan **SIRADAKİ** rozeti ve *Oraya git* düğmesi hangi bölüme gitmen gerektiğini işaret eder; Zor
seviyede yönlendirme yoktur. *📖 Brifing* düğmesiyle vaka dosyasını istediğin zaman yeniden açabilirsin.

## Proje Yapısı

```text
app.py              # Streamlit ana giriş noktası
db/                 # Veritabanı şeması, seed verileri ve kimlik doğrulama (auth.py)
engine/             # Oyun mantığı (delil, sorgu, çelişki, oturum)
ui/                 # Arayüz bileşenleri, not defteri ve tema (theme.py)
tests/              # İzole pytest birim, entegrasyon ve güvenlik testleri
docs/               # Mimari belge, kod kalitesi raporu ve AI günlüğü
```

## Nasıl Çalıştırılır

**Gereksinim: Python 3.11 veya üstü.** (Streamlit ve Pillow'un güvenlik yamalı sürümleri Python 3.9/3.10'u
desteklemez; macOS'taki hazır `python3` genellikle 3.9'dur.) Sürümü `python3 --version` ile kontrol edin; eskiyse
[python.org/downloads](https://www.python.org/downloads/) adresinden ya da macOS'ta `brew install python@3.12` ile kurun.

**macOS / Linux**

```bash
git clone https://github.com/remleknl/dedektif-oyunu.git
cd dedektif-oyunu
python3.12 -m venv .venv            # 3.11 kurduysanız: python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

**Windows (PowerShell)**

```powershell
git clone https://github.com/remleknl/dedektif-oyunu.git
cd dedektif-oyunu
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Oyun tarayıcıda `http://localhost:8501` adresinde açılır. Veritabanı (`data/game.db`) ilk açılışta kendiliğinden
oluşturulur ve üç senaryo (Kolay / Orta / Zor) yüklenir; ayrıca bir kurulum adımı gerekmez. Streamlit ilk
çalıştırmada terminalde e-posta sorarsa boş bırakıp Enter'a basmanız yeterlidir.

Şifre sıfırlama e-postası için `.env` ayarı gerekir; ayar yoksa oyunun geri kalanı normal çalışır
(bkz. [Ortam Değişkenleri](#ortam-değişkenleri-smtp--şifre-sıfırlama)).

## Sorun Giderme

| Belirti | Çözüm |
| --- | --- |
| `pip install` sırasında `No matching distribution found for streamlit>=1.54.0` | Python sürümün 3.11'den eski. Python 3.11+ kurup sanal ortamı (`.venv`) onunla yeniden oluştur. |
| `streamlit: command not found` | Sanal ortam etkin değil: `source .venv/bin/activate` (Windows: `.venv\Scripts\Activate.ps1`). |
| Tarayıcı kendiliğinden açılmıyor | Terminalde `Local URL` satırı görünüyorsa `http://localhost:8501` adresini elle aç. Streamlit ilk çalıştırmada e-posta soruyorsa Enter'a bas ya da `streamlit run app.py --server.headless true` kullan. |
| `Port 8501 is already in use` | Başka bir oyun penceresi açık; onu kapat ya da `streamlit run app.py --server.port 8502` ile başlat. |
| Şifre sıfırlamada "e-posta gönderilemedi" | `.env` yok ya da hatalı. `SMTP_HOST` değeri `smtp.gmail.com` olmalı, `SMTP_PASS` uygulama şifresi olmalı; `.env`'yi değiştirdikten sonra oyunu yeniden başlat. E-postasız deneme için `ALLOW_DEBUG_RESET_CODE=1`. |
| Senaryolar "Hazırlanıyor" görünüyor | Güncel kodu çekip oyunu yeniden başlat; veritabanı senaryoları kendiliğinden yeniler. Sorun sürerse oyun kapalıyken `data/game.db` dosyasını sil (hesaplar da silinir). |

## Testler

```bash
source .venv/bin/activate           # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python -m pytest
```

Testler her seferinde geçici bir veritabanı (`fresh_db`) kullanır; `data/game.db` dosyasına dokunmaz.
PR açmadan önce testlerin geçtiğinden emin olun. Testler her PR'da ve `dev`/`main`'e her push'ta
GitHub Actions ile **Python 3.11** ve **3.12** sürümlerinde otomatik olarak çalışır (`.github/workflows/tests.yml`).

## Kod Kalitesi ve Güvenlik

```bash
pip install -r requirements-dev.txt
ruff check .                        # kod kalitesi
bandit -c pyproject.toml -r .       # statik güvenlik analizi
pip-audit -r requirements.txt       # bağımlılık CVE taraması
```

Ruff, Bandit ve SonarQube Cloud her PR'da `.github/workflows/quality.yml` ile çalışır.
Son ölçüm sonuçları ve SonarQube Cloud kurulum adımları: [docs/kod-kalitesi.md](docs/kod-kalitesi.md)

### Güncel Kalite ve Güvenlik Özeti

| Kontrol | Sonuç |
| --- | --- |
| **pytest** | **86 passed** (Python 3.11 & 3.12 CI yeşil) |
| **SonarCloud** | **Quality Gate Passed** — Maintainability, Security, Reliability: **A** |
| **Bandit** | 3.215 satır tarandı — **0 bulgu** (High/Medium/Low: 0, `#nosec`: 0) |
| **pip-audit** | **No known vulnerabilities found** (`streamlit>=1.54.0`, `pillow>=13.0.0`) |

### Uygulanan OWASP Sertleştirmeleri

- **A01 / A03 (Path Traversal & XSS):** `ui/theme.py` içinde `_safe_asset_path` doğrulamasıyla dizin dışına çıkış engellendi; `mugshot_svg` içinde hex renk doğrulaması (`_HEX_COLOR_RE`) ve güvenli kırpma/HTML escape sırası (`esc(tr_upper(name)[:20])`) uygulandı.
- **A02 / A04 / A07 (Kimlik Doğrulama):** Kullanıcı bulunamadığında sahte PBKDF2 doğrulaması (`_DUMMY_HASH`) çalıştırılarak timing attack riski azaltıldı; eski 100.000 turlu hash'ler başarılı girişte otomatik olarak **600.000 tura** yükseltildi; sıfırlama kodlarının varsayılan olarak döndürülmemesi sağlandı (yalnızca test bayrağı açıkken döner) ve **5 hatalı denemede** kod iptal edildi.
- **A06 (Bağımlılık Güvenliği):** `pip-audit` taramasında tespit edilen 80 bilinen zafiyet kapatılarak `streamlit` ve `pillow` yamalı sürümlere yükseltildi.
- **A09 (Loglama):** `_safe_log_id` ile log kayıtlarında `\r`/`\n` karakterleri temizlenerek log injection engellendi ve kullanıcı kimlik bilgileri maskelendi.

## Geliştirici Branch Kuralları

| Dal | Amaç |
| --- | --- |
| `main` | Prodüksiyon — her hafta sonu merge edilir |
| `dev` | Günlük entegrasyon — feature'lar buraya merge olur |
| `feature/<isim>` | Yeni özellik — `dev`'den açılır, max 3 gün |
| `release/hafta-<N>` | Haftalık release adayı — QA test eder |
| `hotfix/<isim>` | Acil düzeltme — `main`'den açılır |

### Başlangıç

```bash
git clone https://github.com/remleknl/dedektif-oyunu.git
git checkout dev
git checkout -b feature/<benim-isim>
# çalış, commit'le
git push -u origin feature/<benim-isim>
# GitHub'dan dev'e PR aç
```

### Commit Mesajı Formatı (Conventional Commits)

```text
feat: oda navigasyonu eklendi
fix: session yüklenemiyor hatası düzeltildi
chore: requirements.txt güncellendi
test: clue engine unit testleri eklendi
docs: db şeması README'ye eklendi
```

### Haftalık Takvim

```text
Pazartesi   → dev'den feature/* dalları açılır
Perşembe    → feature/* → dev PR açılır, review yapılır
Cuma        → dev'den release/hafta-N açılır, QA test eder
Cuma akşamı → release/hafta-N → main, tag: v0.x.0
```

## Ortam Değişkenleri (SMTP / Şifre Sıfırlama)

Şifre sıfırlama e-postalarının çalışması için kök dizindeki `.env.example` dosyasını `.env` olarak kopyalayıp kendi SMTP bilgilerinizi tanımlayın (`.env` dosyası repoya eklenmemelidir):

| Değişken | Örnek Değer | Açıklama |
| --- | --- | --- |
| `SMTP_HOST` | `smtp.gmail.com` | SMTP sunucu adresi |
| `SMTP_PORT` | `587` | SMTP bağlantı portu |
| `SMTP_USER` | `ornek@gmail.com` | Gönderici hesap kullanıcı adı |
| `SMTP_PASS` | `buraya_uygulama_sifresi_gelecek` | E-posta hesabı uygulama şifresi |
| `SMTP_FROM` | `ornek@gmail.com` | Gönderen e-posta adresi |
| `ALLOW_DEBUG_RESET_CODE` | `1` | *(İsteğe bağlı, yalnızca deneme için)* Kodu e-posta yerine ekranda gösterir |

`.env` dosyasını değiştirdikten sonra oyunu kapatıp yeniden başlatın. Gmail kullanılacaksa `SMTP_HOST`
`smtp.gmail.com` kalmalı, `SMTP_PASS` olarak hesabın normal şifresi değil **uygulama şifresi**
(Google Hesabı → Güvenlik → İki adımlı doğrulama → Uygulama şifreleri) yazılmalıdır.

**E-posta ayarı olmadan şifre sıfırlamayı denemek:** `.env` dosyasına yalnızca `ALLOW_DEBUG_RESET_CODE=1`
satırını yazıp oyunu yeniden başlatın. "Şifremi Unuttum" ekranı e-posta gönderemediğini söyler ama
6 haneli kodu ekranda gösterir; kod ve yeni şifreyle sıfırlama tamamlanabilir. Bu mod yalnızca yerel deneme
içindir, gerçek kullanımda açık bırakılmamalıdır.

## Yapay Zeka Aracı Kullanımı

Proje geliştirme sürecinde **Google Gemini** ve **Anthropic Claude** araçlarından aşağıdaki aşamalarda yararlanılmıştır:

- **Mimari ve Kod Düzenleme:** Katman yapısının iyileştirilmesi, modüller arası veri akışının kontrolü ve okunabilirlik düzenlemeleri.
- **Senaryo Üretimi ve Tutarlılık:** *Son Perde (Kırmızı Kadife)* ve *Apeiron'un Nefesi* vakalarının oda, delil ve şüpheli çelişkileri yapısına uygun hazırlanması; kolay senaryodaki katil motivasyonu eksikliği gibi tutarlılık kontrolleri.
- **UI/UX Geliştirme:** Koyu tema sabitleme, noir vaka dosyası teması, açılış kartı hizalaması ve HUD görev satırı taşma düzeltmeleri.
- **Test Yazımı:** `ui/notebook.py` için izole birim/entegrasyon testlerinin (`tests/test_notebook.py`), senaryo/rehber testlerinin ve OWASP güvenlik sertleştirme testlerinin (`tests/test_engine.py`) oluşturulması ve güncellenmesi.
- **Güvenlik İncelemesi:** Güçlü şifre politikası, zayıf `md5` kullanımının `sha256` ile değiştirilmesi (`ui/theme.py`), OWASP Top 10 kapsamında `db/auth.py` ve `ui/theme.py` sertleştirmeleri, `pip-audit` bağımlılık güncellemeleri ve `.env.example` şablonunun eklenmesi.

Tüm yapay zeka destekli başlıca geliştirme adımlarının özeti için [docs/ai-log.md](docs/ai-log.md) dosyasına bakabilirsiniz.

## Geliştirme Sürecinde Karşılaşılan Zorluklar ve Çözümler

- **GitHub Actions CI ortamından kaynaklı test başarısızlıkları:** Kod yerel ortamda sorunsuz çalışmasına ve tüm testlerden geçmesine rağmen, bulut tarafında Python 3.9 ortamı/imajı kaynaklı nedenlerle GitHub Actions test adımları bir süre başarısız oldu. Yerel `pytest` doğrulamalarıyla kodun doğruluğu teyit edildi, `.github/workflows/tests.yml` yapılandırması takip edilip düzenlendi; güvenlik yamalı Streamlit/Pillow sürümleri Python 3.9'u desteklemediği için CI daha sonra **Python 3.11** ve **3.12**'ye taşındı; testler bu iki sürümde hatasız geçmektedir.
- **SonarCloud Quality Gate (`Coverage on New Code`) barajı:** OWASP sertleştirme PR'ında (`security/owasp-hardening`) yeni eklenen güvenlik satırlarının tamamı henüz test edilmediği için yeni kod kapsamı **%67.9**'da kalarak %80 eşiğini geçemedi. Eksik dallar (`_safe_log_id`, `_DUMMY_HASH`, eski hash'in 600.000 tura yükseltilmesi, varsayılan olarak gizlenen sıfırlama kodu, path traversal engeli, brute-force kilidi, token süresi ve SMTP hata akışı) için ek birim testleri yazıldı; `ui/theme.py` **%100**, genel yeni kod kapsamı ise **%91.1+** seviyesine çıkılarak Quality Gate yeşile döndürüldü.
- **SonarCloud kod tekrarı uyarısı:** Statik SQL verileri içeren `db/seed.sql` dosyasının kod tekrarı (duplication) metriğini yapay olarak yükseltmesi, analiz kapsamı dışında bırakılarak çözüldü ve proje notu **A** seviyesinde sabitlendi.
- **Bağımlılık taramasında (`pip-audit`) 80 bilinen zafiyet ve sürüm senkronizasyonu:** İlk taramada `streamlit 1.50.0` ve `pillow 11.3.0` paketlerinde toplam 80 açık tespit edildi. Paketler yerelde yükseltildikten sonra `pip-audit -r requirements.txt` hâlâ dosya içindeki eski sabit sürümleri okuduğu için uyarı vermeye devam etti; `requirements.txt` dosyası `streamlit>=1.54.0` ve `pillow>=13.0.0` olarak güncellendi, 71 testin tamamı doğrulandı ve tarama **`No known vulnerabilities found`** sonucuna ulaştı.
- **Güvenlik ve ortam yapılandırması:** Kod içindeki zayıf `md5` hash kullanımı `sha256` ile değiştirildi; kimlik doğrulama akışında zamanlama saldırısı, brute-force ve log injection riskleri kapatıldı; SMTP sıfırlama ayarları `.env.example` üzerinden yönetilecek şekilde ayrıldı.
- **Klasörler arası modül erişimi ve `import` yolları:** `ui/` ve `tests/` altındaki dosyaların üst dizindeki `engine/` ve `db/` modüllerine erişiminde yaşanan modül yolu sorunları düzenlendi.
- **Arayüz ve tema okunabilirliği / taşmalar:** Açık tarayıcı temasında yazıların okunmaması koyu temanın sabitlenmesiyle, HUD görev satırı taşmaları ve vaka kartı yükseklik dengesizlikleri ise düzen güncellemeleriyle giderildi.
- **Senaryo verilerinin veritabanı şemasına uyarlanması:** Farklı zorluk seviyelerindeki senaryolar (oda, kanıt ve çelişki matrisleri) ortak veritabanı yapısına uyarlandı ve senaryo filtre testleri güncellendi.
- **Eski yerel veritabanında kalan senaryolar:** Senaryolar yalnızca veritabanı boşken yüklendiği için orta ve zor vakalar eklendikten sonra daha önce oyunu açmış herkeste "Hazırlanıyor" görünmeye devam etti. `seed.sql`'in özeti veritabanında tutularak dosya değişince senaryoların açılışta kendiliğinden yenilenmesi sağlandı; kullanıcı hesapları korunuyor.
- **Şifre sıfırlama e-postası:** Uygulama `.env` dosyasını okumuyordu ve e-posta iki kez soruluyordu. `.env` yükleyicisi eklendi, ekran iki adıma bölündü. Gerçek Gmail denemesinde yeni açılan hesabın Google tarafından geçici olarak engellenmesi ve `SMTP_HOST` satırına yanlışlıkla e-posta adresi yazılması gibi kurulum hataları README'deki sorun giderme tablosuna eklendi.
- **Oynanabilirlik hataları:** Orta senaryoda bir yalanın çürüten delili yoktu, bir başkasının iki delili vardı ve tam puan imkânsızdı; veri düzeltildi ve her yalanın tam bir çürüten delili olduğunu denetleyen test eklendi. Olay yerindeki büyüteçlerin sayfayı yenileyip kaydırma konumunu bozması, büyüteçler Streamlit düğmelerine çevrilerek giderildi.
- **İzole test ortamı:** Not defteri ekranı ve diğer oyun modüllerinin ana veritabanına (`data/game.db`) dokunmadan test edilebilmesi için geçici veritabanı (`fresh_db`) kullanan `pytest` testleri kurgulandı.

## Ekip ve Katkılar

Katkılar GitHub'da birleştirilen PR'lara göre özetlenmiştir.

| GitHub | Başlıca katkılar |
| --- | --- |
| [@remleknl](https://github.com/remleknl) | Veritabanı şeması ve oyun motoru (oturum, delil, sorgu, çelişki), motor ve uçtan uca testler, oyun içi rehber ve brifing, arayüzün noir temayla yeniden tasarımı, CI ve SonarQube Cloud, kurulum ve oynanış düzeltmeleri (#1–#5, #20, #23, #24, #26, #53, #60–#66) |
| [@meyurahu](https://github.com/meyurahu) | Oda görünümü, ambiyans sesleri ve delil çantası, senaryo merkezi, kullanıcı profilleri, Orta ve Zor senaryolar, şifre politikası ve SMTP, OWASP sertleştirmeleri, bağımlılık güncellemeleri, dokümantasyon (#6, #16, #17, #27, #29–#33, #35, #46, #54–#59) |
| [@yaseminnyilmaz](https://github.com/yaseminnyilmaz) | Şüpheli ve sorgulama arayüzü, SQL sorgularının `db` katmanına taşınması, XSS kaçışı (#19, #50, #51) |
| [@aysanoztemel](https://github.com/aysanoztemel) | Not defteri ekranı ve testleri, yapay zekâ kullanım günlüğü (#15, #21, #49) |
| [@cannozel](https://github.com/cannozel) | Suçlama ekranı, hata yönetimi ve oyun mantığı doğrulamaları (#13, #52) |
| [@suheda-0307](https://github.com/suheda-0307) | Oyun sonu ekranı ve senaryo özeti, bağımlılık sürüm sabitleme (#14, #47) |
| [@Aysenurasln](https://github.com/Aysenurasln) | Başlangıç ekranı, mimari belge (#18, #48) |

## Mimari Tasarım

Katman sorumlulukları (`app.py`, `ui/`, `engine/`, `db/`, `tests/`) ve veri akışı şeması için [Mimari Tasarım Belgesi](docs/architecture.md) dosyasına bakın.
