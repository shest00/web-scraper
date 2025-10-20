# Web Scraper

Basit, yapılandırma dosyasıyla çalışan bir web kazıyıcı. `requests` + `BeautifulSoup` kullanır, sayfalama desteği vardır ve CSV veya JSONL çıktı üretir.

## Kurulum

- **Python 3.9+** önerilir.
- Sanal ortam (opsiyonel) oluşturup etkinleştirin.
- Bağımlılıkları kurun:

```bash
pip install -r requirements.txt
```

## Çalıştırma

- Varsayılan örnek konfigürasyonla çalıştırmak için:

```bash
python main.py --config config.json
```

- Çıktı: `output/quotes.csv`

## Yapı

- **`main.py`**: Komut satırı girişi.
- **`scraper/config.py`**: Konfigürasyon yükleme ve doğrulama.
- **`scraper/scraper.py`**: Çekirdek kazıyıcı.
- **`config.json`**: Örnek konfigürasyon (quotes.toscrape.com için).
- **`requirements.txt`**: Python bağımlılıkları.

## Konfigürasyon Şeması (özet)

- **`start_urls`**: Başlangıç URL listesi.
- **`list_selector`**: Liste elemanlarını seçen CSS seçici.
- **`fields`**: Alan tanımları listesi.
  - `name`: Çıktı anahtar adı
  - `selector`: CSS seçici
  - `attr` (opsiyonel): Metin yerine bir öznitelik alınacaksa (ör. `href`)
  - `multiple` (opsiyonel, varsayılan `false`): Birden fazla eşleşmeyi liste olarak döndürür
  - `absolute` (opsiyonel, varsayılan `false`): `attr` bir URL ise kökle birleştirir
- **`pagination`**:
  - `next_selector`: Sonraki sayfa bağlantısını seçen CSS seçici
  - `max_pages`: Her başlangıç URL için maksimum sayfa sayısı
- **`output`**:
  - `format`: `csv` veya `jsonl`
  - `path`: Çıktı dosya yolu
- **`user_agent`**, **`respect_robots`**, **`delay_seconds`**, **`request_timeout`**: Ağ ayarları

## Örnek: Quotes to Scrape

`config.json` dosyası, `https://quotes.toscrape.com/` sitesindeki alıntıları çeker. Alanlar: metin, yazar ve etiketler. Sayfalama `li.next > a` ile ilerler. Çıktı CSV dosyasıdır.

## Gelişmiş Notlar

- **Robots**: `respect_robots: true` yapılırsa `robots.txt` kontrol edilir.
- **JSONL Çıktı**: `output.format`=`jsonl` ile satır başına bir JSON yazılır.
- **Liste Alanlar (CSV)**: Liste değerleri CSV'ye ` | ` ile birleştirilerek yazılır.

## Yapılan Adımlar (Adım Adım)

- **[1]** Proje yapısı oluşturuldu: `scraper/`, `main.py`.
- **[2]** Bağımlılıklar eklendi: `requirements.txt` (requests, beautifulsoup4, lxml).
- **[3]** Konfigürasyon yükleyici yazıldı: `scraper/config.py` (`load_config`).
- **[4]** Çekirdek kazıyıcı geliştirildi: `scraper/scraper.py` (`Scraper` sınıfı; HTTP, ayrıştırma, sayfalama, kaydetme).
- **[5]** Örnek konfigürasyon eklendi: `config.json` (Quotes to Scrape için).

## Özelleştirme

- `config.json` içindeki seçicileri hedef sitenize göre güncelleyin.
- Sayfa başına gecikme için `delay_seconds` ayarlayın.
- URL öznitelikleri için mutlaklaştırma gerekiyorsa alan tanımına `"absolute": true` ekleyin.
