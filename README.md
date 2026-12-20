# Dedektif Oyunu

[![Testler](https://github.com/remleknl/dedektif-oyunu/actions/workflows/tests.yml/badge.svg?branch=dev)](https://github.com/remleknl/dedektif-oyunu/actions/workflows/tests.yml)
[![Kod Kalitesi](https://github.com/remleknl/dedektif-oyunu/actions/workflows/quality.yml/badge.svg?branch=dev)](https://github.com/remleknl/dedektif-oyunu/actions/workflows/quality.yml)
[![Quality Gate](https://sonarcloud.io/api/project_badges/measure?project=remleknl_dedektif-oyunu&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=remleknl_dedektif-oyunu)
[![Maintainability](https://sonarcloud.io/api/project_badges/measure?project=remleknl_dedektif-oyunu&metric=sqale_rating)](https://sonarcloud.io/summary/new_code?id=remleknl_dedektif-oyunu)
[![Security](https://sonarcloud.io/api/project_badges/measure?project=remleknl_dedektif-oyunu&metric=security_rating)](https://sonarcloud.io/summary/new_code?id=remleknl_dedektif-oyunu)
[![Reliability](https://sonarcloud.io/api/project_badges/measure?project=remleknl_dedektif-oyunu&metric=reliability_rating)](https://sonarcloud.io/summary/new_code?id=remleknl_dedektif-oyunu)

Tek kişilik, tarayıcıda oynanan cinayet çözme oyunu. Python + Streamlit + SQLite.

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

Testler her seferinde geçici bir veritabanı kullanır; `data/game.db` dosyasına dokunmaz.
PR açmadan önce testlerin geçtiğinden emin olun. Testler her PR'da ve `dev`/`main`'e her push'ta
GitHub Actions ile Python 3.9 ve 3.12'de otomatik olarak da çalışır (`.github/workflows/tests.yml`).

## Kod Kalitesi ve Güvenlik

```bash
pip install -r requirements-dev.txt
ruff check .                     # kod kalitesi
bandit -c pyproject.toml -r .    # güvenlik
```

Ruff, bandit ve SonarQube Cloud her PR'da `.github/workflows/quality.yml` ile çalışır.
Son ölçüm sonuçları ve SonarQube Cloud kurulum adımları: [docs/kod-kalitesi.md](docs/kod-kalitesi.md)

## Geliştirici Branch Kuralları

| Dal | Amaç |
|-----|------|
| `main` | Prodüksiyon — her hafta sonu merge edilir |
| `dev` | Günlük entegrasyon — feature'lar buraya merge olur |
| `feature/<isim>` | Yeni özellik — `dev`'den açılır, max 3 gün |
| `release/hafta-<N>` | Haftalık release adayı — QA test eder |
| `hotfix/<isim>` | Acil düzeltme — `main`'den açılır |

### Başlangıç

```bash
git clone https://github.com/remleknl/dedektif-oyunu
git checkout dev
git checkout -b feature/<benim-isim>
# çalış, commit'le
git push -u origin feature/<benim-isim>
# GitHub'dan dev'e PR aç
```

### Commit Mesajı Formatı (Conventional Commits)

```
feat: oda navigasyonu eklendi
fix: session yüklenemiyor hatası düzeltildi
chore: requirements.txt güncellendi
test: clue engine unit testleri eklendi
docs: db şeması README'ye eklendi
```

### Haftalık Takvim

```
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

* **Mimari ve Kod Düzenleme:** Katman yapısının iyileştirilmesi, modüller arası veri akışının kontrolü ve okunabilirlik düzenlemeleri.
* **Senaryo Üretimi ve Tutarlılık:** *Son Perde (Kırmızı Kadife)* ve *Apeiron'un Nefesi* vakalarının oda, delil ve şüpheli çelişkileri yapısına uygun hazırlanması; kolay senaryodaki katil motivasyonu eksikliği gibi tutarlılık kontrolleri.
* **UI/UX Geliştirme:** Koyu tema sabitleme, noir vaka dosyası teması, açılış kartı hizalaması ve HUD görev satırı taşma düzeltmeleri.
* **Test Yazımı:** `ui/notebook.py` için izole birim/entegrasyon testlerinin (`tests/test_notebook.py`) ve senaryo/rehber testlerinin oluşturulması ve güncellenmesi.
* **Güvenlik İncelemesi:** Güçlü şifre politikası, zayıf `md5` kullanımının `sha256` ile değiştirilmesi (`ui/theme.py`), kimlik doğrulama akışının sertleştirilmesi ve `.env.example` şablonunun eklenmesi.

Tüm yapay zeka destekli başlıca geliştirme adımlarının özeti için [docs/ai-log.md](docs/ai-log.md) dosyasına bakabilirsiniz.

## Geliştirme Sürecinde Karşılaşılan Zorluklar ve Çözümler

* **Klasörler arası modül erişimi ve `import` yolları:** `ui/` ve `tests/` altındaki dosyaların üst dizindeki `engine/` ve `db/` modüllerine erişiminde yaşanan modül yolu sorunları düzenlendi.
* **Arayüz ve tema okunabilirliği / taşmalar:** Açık tarayıcı temasında yazıların okunmaması koyu temanın sabitlenmesiyle, HUD görev satırı taşmaları ve vaka kartı yükseklik dengesizlikleri ise düzen güncellemeleriyle giderildi.
* **Senaryo verilerinin veritabanı şemasına uyarlanması:** Farklı zorluk seviyelerindeki senaryolar (oda, kanıt ve çelişki matrisleri) ortak veritabanı yapısına uyarlandı ve senaryo filtre testleri güncellendi.
* **İzole test ortamı:** Not defteri ekranı ve diğer oyun modüllerinin ana veritabanına (`data/game.db`) dokunmadan test edilebilmesi için geçici veritabanı (`fresh_db`) kullanan `pytest` testleri kurgulandı.
* **Güvenlik ve ortam yapılandırması:** Kod içindeki zayıf `md5` hash kullanımı `sha256` ile değiştirildi; SMTP sıfırlama ayarları `.env.example` üzerinden yönetilecek şekilde ayrıldı.
* **GitHub Actions CI ortam sorunu:** Bulut ortamında Python 3.9 Docker imajı kaynaklı aksaklıklar karşısında yerel `pytest` doğrulamaları yürütüldü ve `.github/workflows/tests.yml` ayarları takip altına alındı.

### Mimari Tasarım

Katman sorumlulukları (`app.py`, `ui/`, `engine/`, `db/`, `tests/`) ve veri akışı şeması için [Mimari Tasarım Belgesi](docs/architecture.md) dosyasına bakın.

