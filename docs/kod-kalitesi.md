# Kod Kalitesi ve Güvenlik Raporu

Kod kalitesi üç araçla ölçülür. Üçü de her PR'da ve `dev`/`main`'e her push'ta
`.github/workflows/quality.yml` ile otomatik çalışır:

| Araç | Ne ölçer | Ayar |
|---|---|---|
| [Ruff](https://docs.astral.sh/ruff/) | Kod kalitesi: kullanılmayan kod, olası hatalar, import düzeni, sadeleştirme | `pyproject.toml` → `[tool.ruff]` |
| [Bandit](https://bandit.readthedocs.io/) | Güvenlik açıkları: zayıf şifreleme, SQL enjeksiyonu, güvensiz çağrılar | `pyproject.toml` → `[tool.bandit]` |
| [SonarQube Cloud](https://sonarcloud.io) | Bakım kolaylığı, güvenilirlik ve güvenlik notları (A–E), test kapsamı, tekrar eden kod | `sonar-project.properties` |

Ruff ve bandit raporları SonarQube Cloud'a da aktarılır; bulgular tek panelde görünür.

## Son ölçüm (20 Aralık 2026, `dev` @ 1103ba4 üzerine düzeltmelerle)

### Ruff — `ruff check .`

```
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

### Bandit — `bandit -c pyproject.toml -r .`

```
Test results:
	No issues identified.

Code scanned:
	Total lines of code: 2970
	Total lines skipped (#nosec): 0

Run metrics:
	Total issues (by severity):
		Undefined: 0  Low: 0  Medium: 0  High: 0
```

Testler (`tests/`) taramaya dahil değil: testlerdeki `assert` ve sahte şifreler bandit'in doğal olarak
uyardığı ama güvenlik riski olmayan kalıplardır. Hiçbir satır `# nosec` ile susturulmadı.

### Testler

```
60 passed
```

## Yerelde çalıştırma

```bash
pip install -r requirements-dev.txt
ruff check .                     # kod kalitesi
bandit -c pyproject.toml -r .    # güvenlik
python -m pytest --cov=app --cov=db --cov=engine --cov=ui   # testler ve kapsam
```

## SonarQube Cloud kurulumu (repo sahibi, bir kez)

İş akışı ve `sonar-project.properties` hazır; analiz `SONAR_TOKEN` sırrı eklenene kadar atlanır
(ruff, bandit ve testler yine çalışır).

1. https://sonarcloud.io adresine GitHub hesabıyla giriş yap.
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
