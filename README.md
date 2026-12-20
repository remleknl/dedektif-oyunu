# Dedektif Oyunu

[![Testler](https://github.com/remleknl/dedektif-oyunu/actions/workflows/tests.yml/badge.svg?branch=dev)](https://github.com/remleknl/dedektif-oyunu/actions/workflows/tests.yml)
[![Kod Kalitesi](https://github.com/remleknl/dedektif-oyunu/actions/workflows/quality.yml/badge.svg?branch=dev)](https://github.com/remleknl/dedektif-oyunu/actions/workflows/quality.yml)
[![Quality Gate](https://sonarcloud.io/api/project_badges/measure?project=remleknl_dedektif-oyunu&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=remleknl_dedektif-oyunu)
[![Maintainability](https://sonarcloud.io/api/project_badges/measure?project=remleknl_dedektif-oyunu&metric=sqale_rating)](https://sonarcloud.io/summary/new_code?id=remleknl_dedektif-oyunu)
[![Security](https://sonarcloud.io/api/project_badges/measure?project=remleknl_dedektif-oyunu&metric=security_rating)](https://sonarcloud.io/summary/new_code?id=remleknl_dedektif-oyunu)
[![Reliability](https://sonarcloud.io/api/project_badges/measure?project=remleknl_dedektif-oyunu&metric=reliability_rating)](https://sonarcloud.io/summary/new_code?id=remleknl_dedektif-oyunu)

Tek kişilik, tarayıcıda oynanan cinayet çözme oyunu. Python + Streamlit + SQLite.

## Özellikler ve Senaryolar

- **3 Farklı Zorluk Seviyesi:** `easy_karaca`, `medium_vaka` (*Son Perde / Kırmızı Kadife*) ve `hard_vaka` (*Apeiron'un Nefesi*).
- **Oyun Döngüsü:** Odalarda delil toplama, şüphelileri sorgulama, ifadelerle delilleri karşılaştırarak çelişki yakalama, dedektif not defteri ve nihai suçlama.
- **Kullanıcı Hesapları:** Kayıt/giriş, kaldığı oturumdan devam etme veya yeniden başlatma, giriş jetonu doğrulama ve SMTP destekli tek kullanımlık şifre sıfırlama.
- **Noir Vaka Dosyası Arayüzü:** Sabitlenmiş koyu tema, SVG şüpheli kartları (mugshot) ve görev takip HUD'u.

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

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Testler

```bash
pip install -r requirements-dev.txt
python -m pytest
```

Testler her seferinde geçici bir veritabanı (`fresh_db`) kullanır; `data/game.db` dosyasına dokunmaz.
PR açmadan önce testlerin geçtiğinden emin olun. Testler her PR'da ve `dev`/`main`'e her push'ta
GitHub Actions ile **Python 3.9** ve **3.12** sürümlerinde otomatik olarak çalışır (`.github/workflows/tests.yml`).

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
| **pytest** | **71 passed** (Python 3.9 & 3.12 CI yeşil) |
| **SonarCloud** | **Quality Gate Passed** — Maintainability, Security, Reliability: **A** |
| **Bandit** | 3.066 satır tarandı — **0 bulgu** (High/Medium/Low: 0, `#nosec`: 0) |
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
git clone [https://github.com/remleknl/dedektif-oyunu](https://github.com/remleknl/dedektif-oyunu)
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

## Yapay Zeka Aracı Kullanımı

Proje geliştirme sürecinde **Google Gemini** ve **Anthropic Claude** araçlarından aşağıdaki aşamalarda yararlanılmıştır:

- **Mimari ve Kod Düzenleme:** Katman yapısının iyileştirilmesi, modüller arası veri akışının kontrolü ve okunabilirlik düzenlemeleri.
- **Senaryo Üretimi ve Tutarlılık:** *Son Perde (Kırmızı Kadife)* ve *Apeiron'un Nefesi* vakalarının oda, delil ve şüpheli çelişkileri yapısına uygun hazırlanması; kolay senaryodaki katil motivasyonu eksikliği gibi tutarlılık kontrolleri.
- **UI/UX Geliştirme:** Koyu tema sabitleme, noir vaka dosyası teması, açılış kartı hizalaması ve HUD görev satırı taşma düzeltmeleri.
- **Test Yazımı:** `ui/notebook.py` için izole birim/entegrasyon testlerinin (`tests/test_notebook.py`), senaryo/rehber testlerinin ve OWASP güvenlik sertleştirme testlerinin (`tests/test_engine.py`) oluşturulması ve güncellenmesi.
- **Güvenlik İncelemesi:** Güçlü şifre politikası, zayıf `md5` kullanımının `sha256` ile değiştirilmesi (`ui/theme.py`), OWASP Top 10 kapsamında `db/auth.py` ve `ui/theme.py` sertleştirmeleri, `pip-audit` bağımlılık güncellemeleri ve `.env.example` şablonunun eklenmesi.

Tüm yapay zeka destekli başlıca geliştirme adımlarının özeti için [docs/ai-log.md](docs/ai-log.md) dosyasına bakabilirsiniz.

## Geliştirme Sürecinde Karşılaşılan Zorluklar ve Çözümler

- **GitHub Actions CI ortamından kaynaklı test başarısızlıkları:** Kod yerel ortamda sorunsuz çalışmasına ve tüm testlerden geçmesine rağmen, bulut tarafında Python 3.9 ortamı/imajı kaynaklı nedenlerle GitHub Actions test adımları bir süre başarısız oldu. Yerel `pytest` doğrulamalarıyla kodun doğruluğu teyit edildi, `.github/workflows/tests.yml` yapılandırması takip edilip düzenlendi; güncel durumda hem **Python 3.9** hem de **Python 3.12** CI testleri hatasız geçmektedir.
- **SonarCloud Quality Gate (`Coverage on New Code`) barajı:** OWASP sertleştirme PR'ında (`security/owasp-hardening`) yeni eklenen güvenlik satırlarının tamamı henüz test edilmediği için yeni kod kapsamı **%67.9**'da kalarak %80 eşiğini geçemedi. Eksik dallar (`_safe_log_id`, `_DUMMY_HASH`, eski hash'in 600.000 tura yükseltilmesi, varsayılan olarak gizlenen sıfırlama kodu, path traversal engeli, brute-force kilidi, token süresi ve SMTP hata akışı) için ek birim testleri yazıldı; `ui/theme.py` **%100**, genel yeni kod kapsamı ise **%91.1+** seviyesine çıkılarak Quality Gate yeşile döndürüldü.
- **SonarCloud kod tekrarı uyarısı:** Statik SQL verileri içeren `db/seed.sql` dosyasının kod tekrarı (duplication) metriğini yapay olarak yükseltmesi, analiz kapsamı dışında bırakılarak çözüldü ve proje notu **A** seviyesinde sabitlendi.
- **Bağımlılık taramasında (`pip-audit`) 80 bilinen zafiyet ve sürüm senkronizasyonu:** İlk taramada `streamlit 1.50.0` ve `pillow 11.3.0` paketlerinde toplam 80 açık tespit edildi. Paketler yerelde yükseltildikten sonra `pip-audit -r requirements.txt` hâlâ dosya içindeki eski sabit sürümleri okuduğu için uyarı vermeye devam etti; `requirements.txt` dosyası `streamlit>=1.54.0` ve `pillow>=13.0.0` olarak güncellendi, 71 testin tamamı doğrulandı ve tarama **`No known vulnerabilities found`** sonucuna ulaştı.
- **Güvenlik ve ortam yapılandırması:** Kod içindeki zayıf `md5` hash kullanımı `sha256` ile değiştirildi; kimlik doğrulama akışında zamanlama saldırısı, brute-force ve log injection riskleri kapatıldı; SMTP sıfırlama ayarları `.env.example` üzerinden yönetilecek şekilde ayrıldı.
- **Klasörler arası modül erişimi ve `import` yolları:** `ui/` ve `tests/` altındaki dosyaların üst dizindeki `engine/` ve `db/` modüllerine erişiminde yaşanan modül yolu sorunları düzenlendi.
- **Arayüz ve tema okunabilirliği / taşmalar:** Açık tarayıcı temasında yazıların okunmaması koyu temanın sabitlenmesiyle, HUD görev satırı taşmaları ve vaka kartı yükseklik dengesizlikleri ise düzen güncellemeleriyle giderildi.
- **Senaryo verilerinin veritabanı şemasına uyarlanması:** Farklı zorluk seviyelerindeki senaryolar (oda, kanıt ve çelişki matrisleri) ortak veritabanı yapısına uyarlandı ve senaryo filtre testleri güncellendi.
- **İzole test ortamı:** Not defteri ekranı ve diğer oyun modüllerinin ana veritabanına (`data/game.db`) dokunmadan test edilebilmesi için geçici veritabanı (`fresh_db`) kullanan `pytest` testleri kurgulandı.

## Mimari Tasarım

Katman sorumlulukları (`app.py`, `ui/`, `engine/`, `db/`, `tests/`) ve veri akışı şeması için [Mimari Tasarım Belgesi](docs/architecture.md) dosyasına bakın.
