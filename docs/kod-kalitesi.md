# Kod Kalitesi ve Güvenlik Raporu

Kod kalitesi ve güvenlik dört araçla ölçülür. Ruff, Bandit ve SonarQube Cloud her PR'da ve
`dev`/`main`'e her push'ta `.github/workflows/quality.yml` ile otomatik çalışır:

| Araç | Ne ölçer | Ayar |
|---|---|---|
| [Ruff](https://docs.astral.sh/ruff/) | Kod kalitesi: kullanılmayan kod, olası hatalar, import düzeni, sadeleştirme | `pyproject.toml` → `[tool.ruff]` |
| [Bandit](https://bandit.readthedocs.io/) | Güvenlik açıkları: zayıf şifreleme, SQL enjeksiyonu, güvensiz çağrılar | `pyproject.toml` → `[tool.bandit]` |
| [SonarQube Cloud](https://sonarcloud.io) | Bakım kolaylığı, güvenilirlik ve güvenlik notları (A–E), test kapsamı, tekrar eden kod | `sonar-project.properties` |
| [pip-audit](https://pypi.org/project/pip-audit/) | Bağımlılıklarda bilinen güvenlik açıkları (CVE / PYSEC) | `requirements.txt` |

Ruff ve bandit raporları SonarQube Cloud'a da aktarılır; bulgular tek panelde görünür.

## Son ölçüm (20 Aralık 2026)

### Ruff — `ruff check .`

```text
All checks passed!
```

Seçili kurallar: pycodestyle (E, W), pyflakes (F), import sırası (I), bugbear (B), pyupgrade (UP),
sadeleştirme (SIM), bandit güvenlik kuralları (S), ruff kuralları (RUF).

İlk ölçümde 47 bulgu vardı; hepsi giderildi:

| Kural | Sayı | Ne yapıldı |
|---|---|---|
| F401 kullanılmayan import | 14 | Gereksizler silindi; `engine/__init__.py`'deki dışa açılan isimler `__all__` ile belirtildi |
| W292 dosya sonunda satır sonu yok | 11 | Eklendi |
| I001 import sırası | 9 | Sıralandı |
| E402 import dosyanın başında değil | 6 | Kasıtlı: `ui/` dosyaları tek başına çalıştırılabilsin diye importlardan önce `sys.path` ayarlanıyor; satırlar `# noqa: E402` ile işaretlendi |
| SIM117 iç içe `with` | 5 | Tek `with` ifadesinde birleştirildi |
| RUF013 örtük `Optional` | 1 | `Optional[int]` yazıldı |
| RUF015 tek elemanlık dilim | 1 | `next(...)` kullanıldı |

Bilerek kapatılan kurallar: `E501` (arayüzdeki HTML/CSS metinleri uzun satırlar içeriyor) ve
`RUF001–003` (Türkçe metinlerdeki `ı`/`İ` karakterleri hata değil).

### Bandit — `bandit -c pyproject.toml -r app.py db engine ui`

```text
Test results:
	No issues identified.

Code scanned:
	Total lines of code: 3066
	Total lines skipped (#nosec): 0

Run metrics:
	Total issues (by severity):
		Undefined: 0  Low: 0  Medium: 0  High: 0
```

Testler (`tests/`) taramaya dahil değil: testlerdeki `assert` ve sahte şifreler bandit'in doğal olarak
uyardığı ama güvenlik riski olmayan kalıplardır. Hiçbir satır `# nosec` ile susturulmadı.

### pip-audit — `python -m pip_audit -r requirements.txt`

```text
No known vulnerabilities found
```

İlk taramada `streamlit 1.50.0` ve `pillow 11.3.0` paketlerinde toplam **80 bilinen zafiyet** tespit
edildi. `requirements.txt` içinde `streamlit>=1.54.0` ve `pillow>=13.0.0` sürümlerine yükseltilerek
tümü kapatıldı.

### SonarQube Cloud

- **Quality Gate:** Passed
- **Notlar (Overall & New Code):** Maintainability **A**, Reliability **A**, Security **A**
- **New Code Coverage:** `%91.1+` (eşik: `%80`)

### Testler

```text
71 passed
```

*(GitHub Actions üzerinde Python **3.11** ve **3.12** sürümlerinde otomatik olarak doğrulanmaktadır.)*

## Yerelde çalıştırma

```bash
pip install -r requirements-dev.txt
ruff check .                        # kod kalitesi
bandit -c pyproject.toml -r .       # statik güvenlik analizi
pip-audit -r requirements.txt       # bağımlılık CVE taraması
python -m pytest --cov              # testler ve kapsam
```

## Kilit dosyaları (CI bağımlılıkları)

CI, paketleri `requirements/ci-py311.lock.txt` ve `requirements/ci-py312.lock.txt` dosyalarından
`pip install --require-hashes --only-binary :all:` ile kurar: her paket tam sürümüyle ve SHA-256
özetiyle doğrulanır, kaynaktan derleme betiği çalıştırılmaz (SonarQube kuralları S8541, S8544).
Yerelde geliştirme için `requirements-dev.txt` kullanılmaya devam eder.

`requirements.txt` ya da `requirements-dev.txt` değişince kilit dosyalarını yeniden üret
(güncel pip gerekir: `pip install -U pip`):

```bash
for v in 3.11 3.12; do
  pip install --dry-run --ignore-installed --report report-$v.json --only-binary :all: \
    --implementation cp --python-version $v --abi cp${v/./} --abi abi3 --abi none \
    --platform manylinux_2_28_x86_64 --platform manylinux_2_17_x86_64 \
    --platform manylinux2014_x86_64 --platform linux_x86_64 -r requirements-dev.txt
done
```

ardından her rapordaki `install[].metadata.name/version` ve
`install[].download_info.archive_info.hashes.sha256` değerlerini `ad==sürüm --hash=sha256:…`
biçiminde ilgili kilit dosyasına yaz.

> Not: macOS'ta üretirken pip, platforma bağlı koşulları (ör. Streamlit'in yalnızca macOS dışında
> istediği `watchdog`) bilgisayarına göre değerlendirir. Bu yüzden `watchdog` kilit dosyalarına elle
> eklenmiştir; yeniden üretirken onu korumayı unutma.

## Bilinçli olarak kapatılan bulgular

- **`db/db.py` → `init_db()` (S3649):** İki "SQL Injection via file content" bulgusu yanlış alarmdır: oyun açılışta repodaki kendi `db/schema.sql` ve `db/seed.sql` dosyalarını çalıştırır, bu dosyalara kullanıcıdan veri girmez. Sonar'ın güvenlik motoru `# NOSONAR` işaretini dikkate almadığı için bu kural yalnızca `db/db.py` için `sonar-project.properties` içinde (`sonar.issue.ignore.multicriteria`) kapatılmıştır.
- **`db/seed.sql`:** Statik SQL verileri içeren dosya, kod tekrarı (duplication) metriğini yapay olarak yükselttiği için SonarCloud analiz kapsamı dışında bırakılmıştır.

## SonarQube Cloud kurulumu (repo sahibi, bir kez)

İş akışı ve `sonar-project.properties` hazır; analiz `SONAR_TOKEN` sırrı eklenene kadar atlanır
(ruff, bandit ve testler yine çalışır).

1. [https://sonarcloud.io](https://sonarcloud.io) adresine GitHub hesabıyla giriş yap.
2. **+ → Analyze new project** ile `remleknl` organizasyonunu ve `dedektif-oyunu` reposunu içe aktar.
   Organizasyon anahtarı `remleknl`, proje anahtarı `remleknl_dedektif-oyunu` olmalı
   (farklı çıkarsa `sonar-project.properties`'i güncelle).
3. Proje ayarlarında **Administration → Analysis Method → Automatic Analysis**'i kapat
   (analiz GitHub Actions'tan yapılıyor; ikisi birlikte çalışamaz).
4. **My Account → Security** sayfasından bir token oluştur.
5. GitHub'da repo **Settings → Secrets and variables → Actions → New repository secret**:
   ad `SONAR_TOKEN`, değer adım 4'teki token.
6. Herhangi bir PR'da ya da `dev`'e push'ta "Kod Kalitesi" iş akışı analizi SonarQube Cloud'a gönderir;
   notlar proje sayfasında ve README'deki rozetlerde görünür.
