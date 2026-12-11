# 🌿 Fit & Organik AI Yemek Asistanı

Google Gemini (`gemini-2.5-flash`) ve Gradio ile geliştirilmiş, mobil uyumlu ve kişiselleştirilmiş yapay zeka yemek asistanı.

## 📸 Uygulama Ön Gösterimi

### 👋 Kişisel Karşılama & Profil Ekranı
![Karşılama Ekranı](screenshots/giris_ekrani.png)

### 🍳 Tarif Oluşturucu ve Özellikler
![Ana Ekran](screenshots/ana_ekran.png)

## ✨ Özellikler
- **👋 Kişisel Karşılama & Profil:** İsim, yaş, boy, kilo, cinsiyet, aktivite düzeyi ve hedefe göre otomatik **VKİ (BMI)** ve **günlük kalori hedefi** hesaplama.
- **🍳 Kişiselleştirilmiş Tarif Oluşturucu:** Yazılı malzeme ve/veya malzeme fotoğrafıyla kişi sayısı, süre, diyet, öğün, mutfak türü ve alerjen filtrelerine göre besin değerli tarif üretme.
- **🎲 Bugün Ne Pişirsem?:** Kararsız kalındığında tek tıkla sürpriz tarif önerisi ve hızlı malzeme örnekleri.
- **🔊 Sesli Tarif Okuma:** Yemek yaparken tarifi Türkçe olarak sesli dinleme (Web Speech API).
- **💬 Aşçıya Sor:** Üretilen tarif hakkında takip soruları sorabilme.
- **📅 Haftalık Yemek Planlayıcı:** 3–7 günlük kişiselleştirilmiş menü ve kategorize toplu alışveriş listesi oluşturma + `.md` olarak indirme.
- **🔄 Hızlı Malzeme Değiştirici:** Eksik malzemeler için ölçü oranlarıyla pratik ev alternatifleri.
- **⭐ Favoriler & 🖼️ Topluluk Galerisi:** Beğenilen tarifleri kaydetme, puanlama ve yemek fotoğrafı paylaşma.

## 🚀 Kurulum ve Çalıştırma

1. Gerekli kütüphaneleri kurun:
   ```bash
   pip install -r requirements.txt
   ```

2. `.env.example` dosyasını `.env` olarak kopyalayıp kendi Google AI Studio Gemini API anahtarınızı ekleyin:
   ```env
   GEMINI_API_KEY=buraya_kendi_api_anahtarinizi_yazin
   ```

3. Uygulamayı başlatın:
   ```bash
   python app.py
   ```
