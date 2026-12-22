# Yapay Zeka Destekli Geliştirme Günlüğü (AI Log)

Bu belge, **Dedektif Oyunu** projesinde kullanılan yapay zeka araçlarını ve geliştirme sürecindeki başlıca AI destekli adımları özetlemek amacıyla oluşturulmuştur. Kayıtlar mevcut Git geçmişi üzerinden derlenmiştir; ekip üyeleri ilgili kendi geliştirme adımlarını ek detaylarla güncelleyebilir.

## Kullanılan Araçlar

- **Google Gemini:** Senaryo kurgusu ve şema uyarlaması, `ui/notebook.py` ve `tests/test_notebook.py` geliştirme/hata ayıklama desteği, OWASP sertleştirme ve güvenlik testleri (`db/auth.py`, `ui/theme.py`, `tests/test_engine.py`), `pip-audit` bağımlılık temizliği ve dokümantasyon (`README.md` ve bu günlük) hazırlığı.
- **Anthropic Claude:** Ekip üyeleri tarafından arayüz/UX iyileştirmeleri, senaryo tutarlılık kontrolleri, güvenlik incelemeleri ve test/kod düzenleme süreçlerinde kullanılmıştır.

## Başlıca AI Destekli Geliştirme Adımları

### 1. UI/UX Tasarımı, Taşma ve Düzen Düzeltmeleri
- **Koyu tema sabitleme (`2cfc37e`):** Açık tarayıcı temasında okunmayan metinlerin düzeltilmesi.
- **Oyuncu yönlendirme ve erişilebilirlik (`284187e`, `2e31f8b`):** Vaka brifingi ekranı, ilerleme göstergesi, sıradaki adım yönlendirmesi, yüzleştirme butonunun her zaman görünür olması, açıklamalı delil butonları ve çantaya her bölümden erişim.
- **Noir vaka dosyası arayüzü (`f17de01`):** Oyun arayüzünün baştan tasarlanması (`ui/theme.py`, `ui/title_view.py` ve görünüm modülleri).
- **Sayfa başlığı ve favicon (`42484a2`):** Şeffaf favicon ve güncel sayfa başlığının eklenmesi.
- **Taşma ve hizalama düzeltmeleri (`ee9be7c`, `5841d0a`, `80e5a13`):** Açılış kartı hizalaması, zor senaryoya göre vaka kartı yüksekliğinin dengelenmesi, HUD görev satırı taşması ve buton genişliklerinin düzeltilmesi.

### 2. Senaryo Üretimi, Medya ve Tutarlılık Kontrolleri
- **Orta seviye senaryo (`13f3b00`):** *Son Perde (Kırmızı Kadife)* senaryosunun, `title_view` ve ilgili UI güncellemeleriyle eklenmesi.
- **Zor seviye senaryo (`719c063`, `883d3f7`, `459e837`):** *Apeiron'un Nefesi* senaryosunun, oda/ipucu görsellerinin, ambiyans seslerinin ve kapsamlı testlerin eklenmesi; ses seviyelerinin dengelenmesi ve test açıklamalarının güncellenmesi.
- **Tutarlılık düzeltmesi (`bf9da45`):** Kolay senaryodaki katil motivasyonunun vaka raporuna eklenmesi.

### 3. Birim Test, Entegrasyon Testleri ve CI Süreçleri
- **Not defteri testleri (`c6522d5` / PR #21):** `tests/test_notebook.py` ile not defteri modülü için geçici veritabanı (`fresh_db`) üzerinde izole birim ve entegrasyon testlerinin yazılması.
- **Senaryo filtre testi (`04b555b`):** `medium_vaka` verileri eklendikten sonra ilgili testin güncellenmesi.
- **GitHub Actions CI (`64cae2f`, `031893f`):** `.github/workflows/tests.yml` test iş akışının ve `.gitignore` ayarlarının eklenmesi; Python 3.9 Docker imajı yapılandırması.
- **Yeni test dosyaları:** `tests/test_game_guide.py`, `tests/test_hard_scenario.py` ve güvenlik doğrulama testlerinin (`tests/test_engine.py` genişletmeleri dahil) kapsam dahil edilmesi; toplam test sayısı **71 passed** seviyesine ulaştı.

### 4. Güvenlik (OWASP) İyileştirmeleri ve Kalite Çalışmaları
- **Kimlik doğrulama ve parola politikası (`ee9be7c`):** Güçlü şifre kuralı ve SMTP üzerinden şifre sıfırlama kodu akışının eklenmesi.
- **Zayıf hash algoritmasının değiştirilmesi (`eeb2355`):** `ui/theme.py` içinde zayıf `md5` yerine `sha256` kullanımına geçilmesi.
- **Auth ve yapılandırma sertleştirmesi (`e1945cf`):** Kimlik doğrulama ve şifre sıfırlama akışlarının sertleştirilmesi, hassas SMTP ayarlarının repoya gömülmesini önlemek için `.env.example` şablonunun eklenmesi.
- **OWASP Top 10 sertleştirmesi (`security/owasp-hardening`):**
  - `ui/theme.py`: Path traversal engeli (`_safe_asset_path`), hex renk doğrulaması ve XSS'e karşı güvenli HTML escape/kırpma sırası.
  - `db/auth.py`: Timing attack azaltımı (`_DUMMY_HASH`), eski hash'lerin otomatik **600.000 turlu** PBKDF2'ye yükseltilmesi, sıfırlama kodlarının varsayılan olarak gizlenmesi, **5 hatalı denemede** kod iptali ve log injection maskeleme (`_safe_log_id`).
- **SonarCloud Quality Gate ve kapsam iyileştirmesi:** Yeni kod kapsamı eksik güvenlik dallarına (SMTP hata/başarı, brute-force kilidi, token süresi, bozuk hash formatı, kayıt çakışmaları) yazılan birim testlerle `%67.9` → **`%91.1+`** seviyesine çıkarıldı (`ui/theme.py` **%100**); `db/seed.sql` analiz dışı bırakılarak kod tekrarı çözüldü ve proje notu **A** olarak sabitlendi.
- **Bağımlılık güvenliği (`chore/update-dependencies`):** `pip-audit` taramasında tespit edilen 80 bilinen zafiyet kapatılarak `requirements.txt` içinde `streamlit>=1.54.0` ve `pillow>=13.0.0` sürümlerine geçildi (`No known vulnerabilities found`).
- **Dokümantasyon güncellemeleri (`docs/update-readme`):** `README.md` dosyasına güncel kalite/güvenlik tablosu, OWASP özeti, proje yapısı ve çözülen teknik zorluklar eklendi.

## Doğrulama Yaklaşımı

Yapay zeka araçlarından alınan kod, test, güvenlik ve senaryo önerileri doğrudan üretime alınmadan önce:
1. Yerel ortamda `python -m pytest` (**71 passed**) ve Streamlit arayüz kontrolleri,
2. Statik güvenlik ve bağımlılık taramaları (`bandit`: **0 bulgu**, `pip-audit`: **0 açık**),
3. GitHub Actions CI (Python **3.9** ve **3.12**) ve **SonarQube Cloud** (**Grade A / Quality Gate Passed**) analizleri ile doğrulanmış; PR incelemeleri üzerinden `dev` dalına dahil edilmiştir.
