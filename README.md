# Sınav Oturma Planı (Streamlit)

**Bilişim Sistemleri Mühendisliğine Giriş** dersi ödevi kapsamında geliştirilmiş, **simulated annealing (benzetimli tavlama)** algoritmasıyla çevredeki 8 komşudan kaynaklanan kopya riskini en aza indirmeyi amaçlayan etkileşimli bir sınav oturma planı uygulamasıdır.

## Özellikler
- **Salon ayarları:** Her salon için özel satır/sütun sayısı ve kullanılmayan koltuk tanımlama (`satır-sütun` biçiminde)
- **Öğrenci listesi:** Tablo üzerinden elle düzenleme veya CSV yükleme (önceki sınav komşuluk geçmişi dahil)
- **Öğrenci bazlı risk ayarları:** Her öğrenci için ayrı dikkat seviyesi (`Düşük` / `Normal` / `Yüksek` / `Çok Yüksek`), ek risk ve faktör çarpanları
- **Hazır risk profilleri:** Hızlı geçiş sağlayan profiller (`Hafif` / `Orta` / `Sıkı`) ve tüm ağırlıklar için manuel ayar sürgüleri
- **Görsel oturma planı:** Renk kodlu salon krokisi, koltuk riski dağılımı ve en riskli çiftlerin *neden* riskli olduğunu gösteren döküm
- **Dışa aktarma:** Sonraki sınavlarda kullanılmak üzere indirilebilir oturma planı (`oturma_plani.csv`) ve komşuluk geçmişi (`komsuluk_gecmisi.csv`)

## Kurulum ve Çalıştırma
```bash
pip install -r requirements.txt
python -m streamlit run sinav_oturma_plani.py
