import datetime
import json
import os
import re

import gradio as gr
from dotenv import load_dotenv
from google import genai
from PIL import Image

# ----------------- YAPILANDIRMA VE KLASÖRLER -----------------
load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GALERI_KLASORU = os.path.join(BASE_DIR, "galeri")
VERI_KLASORU = os.path.join(BASE_DIR, "veriler")
FAVORILER_DOSYASI = os.path.join(VERI_KLASORU, "favoriler.json")
GALERI_META_DOSYASI = os.path.join(VERI_KLASORU, "galeri_meta.json")
PUANLAR_DOSYASI = os.path.join(VERI_KLASORU, "puanlar.json")
SON_TARIF_DOSYASI = os.path.join(VERI_KLASORU, "son_tarif.md")
HAFTALIK_PLAN_DOSYASI = os.path.join(VERI_KLASORU, "haftalik_plan.md")
PROFIL_DOSYASI = os.path.join(VERI_KLASORU, "profil.json")

VARSAYILAN_PROFIL = {
    "isim": "",
    "yas": 24,
    "boy": 165,
    "kilo": 58,
    "cinsiyet": "Kadın",
    "aktivite": "Hafif Aktif (Haftada 1-3 gün)",
    "hedef": "Kilomu Korumak",
}

os.makedirs(GALERI_KLASORU, exist_ok=True)
os.makedirs(VERI_KLASORU, exist_ok=True)

API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
MODEL_NAME = "gemini-2.5-flash"
client = genai.Client(api_key=API_KEY) if API_KEY else None


# ----------------- FERAH & ORGANİK TEMA VE CSS -----------------
ORGANIC_THEME = gr.themes.Soft(
    primary_hue="emerald",
    secondary_hue="green",
    neutral_hue="slate",
    radius_size=gr.themes.sizes.radius_lg,
    font=[gr.themes.GoogleFont("Plus Jakarta Sans"), "system-ui", "sans-serif"],
).set(
    body_background_fill="#f1f7f3",
    body_background_fill_dark="#101a14",
    block_background_fill="#ffffff",
    block_border_color="#d8e8dd",
    block_border_width="1px",
    block_shadow="0 8px 24px rgba(21, 128, 61, 0.06)",
    button_primary_background_fill="linear-gradient(135deg, #16a34a 0%, #15803d 100%)",
    button_primary_background_fill_hover="linear-gradient(135deg, #15803d 0%, #166534 100%)",
    button_primary_text_color="#ffffff",
    button_secondary_background_fill="#ecfdf3",
    button_secondary_background_fill_hover="#dcfce7",
    button_secondary_text_color="#166534",
    button_secondary_border_color="#bbf7d0",
)

CUSTOM_CSS = """
.gradio-container {
    max-width: 1220px !important;
    margin: 0 auto !important;
    padding-top: 18px !important;
}

.hero-banner {
    background: linear-gradient(135deg, #e8f5ec 0%, #d4eee0 55%, #f3faf5 100%);
    border: 1px solid #c5e3cf;
    border-radius: 22px;
    padding: 26px 30px;
    margin-bottom: 18px;
    box-shadow: 0 10px 30px rgba(21, 128, 61, 0.08);
}

.hero-banner h1 {
    margin: 0 0 8px 0 !important;
    font-size: 2rem !important;
    font-weight: 800 !important;
    color: #14532d !important;
    letter-spacing: -0.02em;
}

.hero-banner p {
    margin: 0 0 14px 0 !important;
    color: #365743 !important;
    font-size: 1.02rem !important;
}

.hero-badges {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}

.hero-badge {
    background: rgba(255, 255, 255, 0.85);
    color: #166534;
    border: 1px solid #bbf7d0;
    border-radius: 999px;
    padding: 5px 13px;
    font-size: 0.84rem;
    font-weight: 600;
}

.tarif-karti {
    background: #ffffff;
    border: 1px solid #d8e8dd;
    border-radius: 18px;
    padding: 22px 26px;
    box-shadow: 0 6px 20px rgba(21, 128, 61, 0.05);
}

.adim-baslik {
    color: #14532d !important;
    font-weight: 700 !important;
    margin: 14px 0 6px 0 !important;
    padding-bottom: 6px;
    border-bottom: 2px solid #d8e8dd;
}

.tab-nav button {
    border-radius: 12px !important;
    font-weight: 600 !important;
    padding: 10px 16px !important;
    transition: all 0.2s ease !important;
}

.tab-nav button.selected {
    background: #15803d !important;
    color: #ffffff !important;
    border-color: #15803d !important;
}

button.primary {
    border-radius: 12px !important;
    font-weight: 700 !important;
    box-shadow: 0 4px 12px rgba(22, 163, 74, 0.22) !important;
}

button.secondary {
    border-radius: 12px !important;
    font-weight: 600 !important;
}

/* Mobil ve Dar Ekran Uyumluluğu (Sığmayan Satırlar Otomatik Alt Alta Geçer) */
@media (max-width: 900px) {
    .gradio-container {
        padding: 10px 10px !important;
    }
    .gradio-container .gr-row,
    .gradio-container .row {
        flex-wrap: wrap !important;
    }
    .hero-banner {
        padding: 18px 16px !important;
        border-radius: 16px !important;
    }
    .hero-banner h1 {
        font-size: 1.45rem !important;
    }
    .hero-banner p {
        font-size: 0.92rem !important;
    }
    .hero-badge {
        font-size: 0.76rem !important;
        padding: 4px 10px !important;
    }
    .tarif-karti {
        padding: 14px 14px !important;
    }
    button.primary, button.secondary {
        min-height: 44px !important;
        font-size: 0.95rem !important;
    }
    .tab-nav button {
        padding: 8px 12px !important;
        font-size: 0.88rem !important;
    }
}
"""


def hero_html_olustur(isim="", kalori_bilgi=""):
    temiz_isim = (isim or "").strip()
    baslik = (
        f"🌿 Merhaba {temiz_isim}! Fit &amp; Organik AI Yemek Asistanın Hazır"
        if temiz_isim
        else "🌿 Fit &amp; Organik AI Yemek Asistanı"
    )
    alt_satir = (
        "Elindeki malzemelerle sana özel dengeli, besin değerli tarifler oluştur; "
        "haftalık menünü planla ve ellerin doluyken tarifi sesli dinle."
    )
    kalori_rozeti = f'<span class="hero-badge">🔥 {kalori_bilgi}</span>' if kalori_bilgi else ""
    return f"""
<div class="hero-banner">
    <h1>{baslik}</h1>
    <p>{alt_satir}</p>
    <div class="hero-badges">
        <span class="hero-badge">🥗 Kişisel Diyet &amp; Filtreler</span>
        <span class="hero-badge">🎲 Sürpriz Tarif</span>
        <span class="hero-badge">🔊 Sesli Okuma</span>
        <span class="hero-badge">📅 Haftalık Planlayıcı</span>
        <span class="hero-badge">🔄 Malzeme Değiştirici</span>
        {kalori_rozeti}
    </div>
</div>
"""


GIRIS_BANNER_HTML = """
<div class="hero-banner" style="text-align: center; padding: 34px 28px;">
    <h1>🌿 Fit &amp; Organik AI Yemek Asistanı'na Hoş Geldin!</h1>
    <p>Sana isminle hitap edebilmem ve tariflerini ihtiyaçlarına göre hazırlayabilmem için önce seni kısaca tanıyalım.</p>
</div>
"""

# Tarayıcı Web Speech API ile Türkçe sesli okuma JS kodları
SESLI_OKU_JS = """
(tarifMetni) => {
    if (!('speechSynthesis' in window)) {
        alert('Tarayıcınız sesli okuma özelliğini desteklemiyor.');
        return;
    }
    window.speechSynthesis.cancel();
    if (!tarifMetni || !tarifMetni.trim()) {
        alert('Önce bir tarif oluşturmalısınız.');
        return;
    }
    const temizMetin = tarifMetni
        .replace(/[#*`_~>|]/g, ' ')
        .replace(/\\n+/g, '. ')
        .replace(/\\s+/g, ' ')
        .trim();
    const konusma = new SpeechSynthesisUtterance(temizMetin);
    konusma.lang = 'tr-TR';
    konusma.rate = 1.0;
    window.speechSynthesis.speak(konusma);
}
"""

SES_DURDUR_JS = """
() => {
    if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel();
    }
}
"""


# ----------------- JSON DEPOLAMA YARDIMCILARI -----------------
def _json_oku(dosya_yolu, varsayilan):
    if not os.path.exists(dosya_yolu):
        return varsayilan
    try:
        with open(dosya_yolu, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return varsayilan


def _json_yaz(dosya_yolu, veri):
    with open(dosya_yolu, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=2)


# ----------------- KİŞİSEL PROFİL VE KALORİ HESAPLAMA -----------------
def profil_getir():
    kayitli = _json_oku(PROFIL_DOSYASI, {})
    profil = dict(VARSAYILAN_PROFIL)
    if isinstance(kayitli, dict):
        profil.update({k: v for k, v in kayitli.items() if v is not None})
    return profil


def kalori_ve_vki_hesapla(profil):
    yas = float(profil.get("yas") or 24)
    boy = float(profil.get("boy") or 165)
    kilo = float(profil.get("kilo") or 58)
    cinsiyet = profil.get("cinsiyet") or "Kadın"
    aktivite = profil.get("aktivite") or "Hafif Aktif (Haftada 1-3 gün)"
    hedef = profil.get("hedef") or "Kilomu Korumak"

    boy_m = max(boy / 100.0, 0.5)
    vki = kilo / (boy_m * boy_m)

    if vki < 18.5:
        vki_durum = "Zayıf"
    elif vki < 25:
        vki_durum = "Normal"
    elif vki < 30:
        vki_durum = "Fazla Kilolu"
    else:
        vki_durum = "Yüksek"

    # Mifflin-St Jeor BMR formülü
    if cinsiyet == "Erkek":
        bmr = 10 * kilo + 6.25 * boy - 5 * yas + 5
    elif cinsiyet == "Kadın":
        bmr = 10 * kilo + 6.25 * boy - 5 * yas - 161
    else:
        bmr = 10 * kilo + 6.25 * boy - 5 * yas - 78

    carpanlar = {
        "Hareketsiz (Masa başı)": 1.2,
        "Hafif Aktif (Haftada 1-3 gün)": 1.375,
        "Orta Aktif (Haftada 3-5 gün)": 1.55,
        "Çok Aktif (Haftada 6-7 gün)": 1.725,
    }
    gunluk = bmr * carpanlar.get(aktivite, 1.375)

    if hedef == "Sağlıklı Kilo Vermek":
        hedef_kalori = max(1200, round(gunluk - 350))
    elif hedef == "Kas / Kilo Almak":
        hedef_kalori = round(gunluk + 300)
    else:
        hedef_kalori = round(gunluk)

    return round(vki, 1), vki_durum, round(bmr), hedef_kalori


def profil_ozet_metni(profil):
    isim = (profil.get("isim") or "Misafir").strip() or "Misafir"
    vki, vki_durum, bmr, hedef_kalori = kalori_ve_vki_hesapla(profil)
    return (
        f"👤 **Merhaba {isim}!** Profilin aktif: "
        f"{int(profil['yas'])} yaş • {int(profil['boy'])} cm • {int(profil['kilo'])} kg • {profil['cinsiyet']}  \n"
        f"📊 **VKİ (BMI):** `{vki}` ({vki_durum}) | "
        f"⚡ **Bazal Metabolizma:** `{bmr} kcal` | "
        f"🔥 **Günlük Hedef:** `{hedef_kalori} kcal` ({profil['hedef']})"
    )


def profil_prompt_baglami(profil=None):
    aktif = profil if isinstance(profil, dict) and profil.get("isim") else profil_getir()
    isim = (aktif.get("isim") or "Misafir").strip() or "Misafir"
    vki, vki_durum, _, hedef_kalori = kalori_ve_vki_hesapla(aktif)
    return (
        f"- Kullanıcı Adı: {isim} (Cevabın başında mutlaka 'Merhaba {isim}!' şeklinde sıcak ve samimi hitap et)\n"
        f"- Fiziksel Profil: {int(aktif['yas'])} yaş, {int(aktif['boy'])} cm boy, {int(aktif['kilo'])} kg, "
        f"Cinsiyet: {aktif['cinsiyet']}, VKİ: {vki} ({vki_durum})\n"
        f"- Aktivite & Hedef: {aktif['aktivite']} | Hedef: {aktif['hedef']} | "
        f"Günlük Tahmini Kalori İhtiyacı: ~{hedef_kalori} kcal\n"
    )


def giris_tamamla(isim, yas, boy, kilo, cinsiyet, aktivite, hedef):
    temiz_isim = (isim or "").strip()
    if not temiz_isim:
        return (
            "⚠️ Lütfen başlamak için önce adını yaz.",
            gr.update(visible=True),
            gr.update(visible=False),
            dict(VARSAYILAN_PROFIL),
            gr.update(),
            gr.update(),
            gr.update(),
            gr.update(),
            gr.update(),
            gr.update(),
            gr.update(),
            gr.update(),
            gr.update(),
            gr.update(),
        )

    yeni_profil = {
        "isim": temiz_isim,
        "yas": int(yas or 24),
        "boy": int(boy or 165),
        "kilo": int(kilo or 58),
        "cinsiyet": cinsiyet or "Kadın",
        "aktivite": aktivite or "Hafif Aktif (Haftada 1-3 gün)",
        "hedef": hedef or "Kilomu Korumak",
    }
    _json_yaz(PROFIL_DOSYASI, yeni_profil)
    _, _, _, hedef_kalori = kalori_ve_vki_hesapla(yeni_profil)
    yeni_hero = hero_html_olustur(temiz_isim, f"Günlük Hedef: ~{hedef_kalori} kcal")
    ozet = profil_ozet_metni(yeni_profil)
    karsilama_md = (
        f"### 🌿 Merhaba {temiz_isim}, Hazır Mısın?\n"
        "Sol taraftan malzemelerini yazabilir, hazır örneklerden birine tıklayabilir "
        "ya da kararsızsan **🎲 Bugün Ne Pişirsem?** butonuna basabilirsin."
    )
    return (
        "",
        gr.update(visible=False),
        gr.update(visible=True),
        yeni_profil,
        yeni_hero,
        ozet,
        karsilama_md,
        temiz_isim,
        yeni_profil["yas"],
        yeni_profil["boy"],
        yeni_profil["kilo"],
        yeni_profil["cinsiyet"],
        yeni_profil["aktivite"],
        yeni_profil["hedef"],
    )


def profil_kaydet(isim, yas, boy, kilo, cinsiyet, aktivite, hedef):
    temiz_isim = (isim or "").strip() or "Misafir"
    yeni_profil = {
        "isim": temiz_isim,
        "yas": int(yas or 24),
        "boy": int(boy or 165),
        "kilo": int(kilo or 58),
        "cinsiyet": cinsiyet,
        "aktivite": aktivite,
        "hedef": hedef,
    }
    _json_yaz(PROFIL_DOSYASI, yeni_profil)
    _, _, _, hedef_kalori = kalori_ve_vki_hesapla(yeni_profil)
    yeni_hero = hero_html_olustur(temiz_isim, f"Günlük Hedef: ~{hedef_kalori} kcal")
    ozet = "✅ **Profilin güncellendi!**\n\n" + profil_ozet_metni(yeni_profil)
    return yeni_profil, yeni_hero, ozet


def _resim_pil_cevir(yuklenen_resim):
    if yuklenen_resim is None:
        return None
    if isinstance(yuklenen_resim, Image.Image):
        return yuklenen_resim
    if isinstance(yuklenen_resim, str) and os.path.exists(yuklenen_resim):
        return Image.open(yuklenen_resim)
    try:
        return Image.fromarray(yuklenen_resim)
    except Exception:
        return None


def _tarif_basligi_cikar(tarif_metni):
    for satir in tarif_metni.splitlines():
        temiz = satir.strip()
        if temiz.startswith("#"):
            baslik = re.sub(r"^#+\s*", "", temiz)
            baslik = baslik.replace("**", "").strip()
            if baslik:
                return baslik[:80]
    return "Özel AI Tarifi"


def _alisveris_listesi_ayir(yanit_metni):
    ayirici = "---ALISVERIS---"
    if ayirici in yanit_metni:
        parcalar = yanit_metni.split(ayirici, 1)
        return parcalar[0].strip(), parcalar[1].strip()
    return yanit_metni.strip(), "Alışveriş listesi tarifin malzeme bölümünde yer almaktadır."


def _mesaj_metni(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        metinler = []
        for parca in content:
            if isinstance(parca, dict) and "text" in parca:
                metinler.append(str(parca["text"]))
            elif isinstance(parca, str):
                metinler.append(parca)
        return "\n".join(metinler)
    return str(content)


# ----------------- TARİF ÜRETME FONKSİYONLARI -----------------
def tarif_uret(
    malzemeler_metin,
    yuklenen_resim,
    kisi_sayisi,
    sure,
    diyet,
    ogun,
    mutfak,
    istenmeyen,
    profil_state=None,
    mod="normal",
):
    """Gemini API kullanarak kişiselleştirilmiş, besin değerli veya sürpriz tarif üretir."""
    if client is None:
        hata = (
            "⚠️ **GEMINI_API_KEY bulunamadı!**\n\n"
            "Lütfen proje klasöründeki `.env` dosyasına `GEMINI_API_KEY=...` şeklinde API anahtarınızı ekleyin."
        )
        return hata, "", "", gr.update(visible=False), [], gr.update(visible=False)

    if mod != "surpriz" and not malzemeler_metin and yuklenen_resim is None:
        uyari = "Lütfen malzeme yazın, fotoğraf yükleyin ya da **🎲 Bugün Ne Pişirsem?** butonuna tıklayın."
        return uyari, "", "", gr.update(visible=False), [], gr.update(visible=False)

    if mod == "surpriz":
        prompt_metin = (
            "Sen yaratıcı ve modern bir şefsin. Kullanıcı bugün ne pişireceğine karar veremiyor. "
            "Aşağıdaki tercihlere uygun, mevsimsel, evde kolayca bulunabilecek malzemelerle "
            "sürpriz ve iştah açıcı bir tarif öner:\n\n"
        )
    else:
        prompt_metin = (
            "Sen profesyonel bir şef ve beslenme uzmanısın. Aşağıdaki kullanıcı bilgilerine ve "
            "tercihlerine göre yaratıcı, lezzetli ve uygulanabilir bir yemek tarifi hazırla:\n\n"
        )

    if malzemeler_metin and malzemeler_metin.strip():
        prompt_metin += f"- Eldeki Malzemeler: {malzemeler_metin.strip()}\n"

    resim_objesi = _resim_pil_cevir(yuklenen_resim)
    if resim_objesi is not None and mod != "surpriz":
        prompt_metin += "- Gönderilen görseldeki malzemeleri de analiz et ve tarife dahil et.\n"

    prompt_metin += (
        profil_prompt_baglami(profil_state)
        + f"- Kişi Sayısı: {int(kisi_sayisi)} kişilik\n"
        f"- Maksimum Süre: {sure}\n"
        f"- Beslenme / Diyet Tercihi: {diyet}\n"
        f"- Öğün Türü: {ogun}\n"
        f"- Mutfak Türü: {mutfak}\n"
    )

    if istenmeyen and istenmeyen.strip():
        prompt_metin += f"- KESİNLİKLE KULLANILMAYACAK (Alerjen/İstenmeyen) Malzemeler: {istenmeyen.strip()}\n"

    prompt_metin += """
Lütfen cevabını Türkçe ve düzenli Markdown formatında şu bölümlerle ver:
1. `# Yaratıcı Tarif Adı` (en üstte tek satır)
2. **Özet Bilgi:** Hazırlama süresi, pişirme süresi, kişi sayısı ve zorluk derecesi.
3. **Malzemeler:** Kişi sayısına göre tam ölçülü liste (tuz, yağ, baharat gibi temel malzemeleri ekleyebilirsin).
4. **Adım Adım Yapılışı:** Numaralandırılmış, anlaşılır talimatlar ve 1 şef ipucu.
5. **Tahmini Besin Değerleri (1 Porsiyon):** Markdown tablosu halinde Kalori (kcal), Protein (g), Karbonhidrat (g), Yağ (g).

Ardından cevabın EN SONUNA tam olarak `---ALISVERIS---` satırını koy ve altına bu tarif için kopyalanabilir sade bir alışveriş / eksik malzeme listesi yaz (her satırda `- Malzeme (miktar)` şeklinde).
"""

    if mod == "farkli":
        prompt_metin += (
            "\nÖNEMLİ: Daha önce önerdiğinden TAMAMEN FARKLI bir yemek türü, "
            "farklı bir pişirme tekniği ve farklı bir lezzet profili sun."
        )

    try:
        icerik = (
            [prompt_metin, resim_objesi]
            if (resim_objesi is not None and mod != "surpriz")
            else prompt_metin
        )
        response = client.models.generate_content(model=MODEL_NAME, contents=icerik)
        ham_metin = response.text or "Tarif oluşturulamadı."
        tarif_metni, alisveris_metni = _alisveris_listesi_ayir(ham_metin)

        with open(SON_TARIF_DOSYASI, "w", encoding="utf-8") as f:
            f.write(tarif_metni + "\n\n## Alışveriş Listesi\n" + alisveris_metni)

        return (
            tarif_metni,
            tarif_metni,
            alisveris_metni,
            gr.update(visible=True),
            [],
            gr.update(value=SON_TARIF_DOSYASI, visible=True),
        )
    except Exception as e:
        hata = f"Tarif oluşturulurken bir hata meydana geldi: {e}"
        return hata, "", "", gr.update(visible=False), [], gr.update(visible=False)


def tamamen_farkli_tarif(malzemeler_metin, yuklenen_resim, kisi_sayisi, sure, diyet, ogun, mutfak, istenmeyen, profil_state=None):
    return tarif_uret(malzemeler_metin, yuklenen_resim, kisi_sayisi, sure, diyet, ogun, mutfak, istenmeyen, profil_state=profil_state, mod="farkli")


def surpriz_tarif_uret(malzemeler_metin, yuklenen_resim, kisi_sayisi, sure, diyet, ogun, mutfak, istenmeyen, profil_state=None):
    return tarif_uret(malzemeler_metin, yuklenen_resim, kisi_sayisi, sure, diyet, ogun, mutfak, istenmeyen, profil_state=profil_state, mod="surpriz")


# ----------------- AŞÇIYA SOR (TAKİP SOHBETİ) -----------------
def asciya_sor(soru, sohbet_gecmisi, aktif_tarif, profil_state=None):
    sohbet_gecmisi = list(sohbet_gecmisi or [])
    if not soru or not soru.strip():
        return "", sohbet_gecmisi

    if client is None:
        sohbet_gecmisi.append({"role": "user", "content": soru})
        sohbet_gecmisi.append({"role": "assistant", "content": "⚠️ GEMINI_API_KEY ayarlı değil."})
        return "", sohbet_gecmisi

    if not aktif_tarif:
        sohbet_gecmisi.append({"role": "user", "content": soru})
        sohbet_gecmisi.append(
            {"role": "assistant", "content": "Önce bir tarif oluşturursan o tarif hakkında her şeyi sorabilirsin! 👨‍🍳"}
        )
        return "", sohbet_gecmisi

    gecmis_metin = ""
    for mesaj in sohbet_gecmisi[-6:]:
        rol = "Kullanıcı" if mesaj.get("role") == "user" else "Şef"
        gecmis_metin += f"{rol}: {_mesaj_metni(mesaj.get('content', ''))}\n"

    profil = profil_state if isinstance(profil_state, dict) and profil_state.get("isim") else profil_getir()
    kullanici_isim = (profil.get("isim") or "Misafir").strip() or "Misafir"
    prompt = (
        f"Sen yardımsever, pratik bir şefsin. Kullanıcıya ({kullanici_isim}) samimi şekilde ismiyle hitap edebilirsin. "
        "Kullanıcının elindeki güncel tarif aşağıda:\n\n"
        f"{aktif_tarif}\n\n"
        f"Önceki sohbet:\n{gecmis_metin}\n"
        f"Kullanıcının yeni sorusu: {soru.strip()}\n\n"
        "Kısa, net, uygulanabilir ve Türkçe cevap ver."
    )

    try:
        response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
        cevap = response.text or "Şu an yanıt üretemedim."
    except Exception as e:
        cevap = f"Yanıt alınırken hata oluştu: {e}"

    sohbet_gecmisi.append({"role": "user", "content": soru.strip()})
    sohbet_gecmisi.append({"role": "assistant", "content": cevap})
    return "", sohbet_gecmisi


# ----------------- HAFTALIK YEMEK PLANLAYICI -----------------
def haftalik_plan_olustur(gun_sayisi, kisi_sayisi, diyet_hedefi, ogunler, ekstra_not, profil_state=None):
    if client is None:
        return "⚠️ GEMINI_API_KEY ayarlı değil.", "", gr.update(visible=False)

    secili_ogunler = ", ".join(ogunler) if ogunler else "Kahvaltı, Akşam"
    prompt = (
        f"Sen uzman bir diyetisyen ve menü planlayıcısısın. Aşağıdaki kişisel profil ve kriterlere göre "
        f"{int(gun_sayisi)} günlük dengeli, pratik ve lezzetli bir yemek planı oluştur:\n"
        f"{profil_prompt_baglami(profil_state)}"
        f"- Kişi Sayısı: {int(kisi_sayisi)}\n"
        f"- Beslenme Hedefi / Diyet: {diyet_hedefi}\n"
        f"- Planlanacak Öğünler: {secili_ogunler}\n"
    )
    if ekstra_not and ekstra_not.strip():
        prompt += f"- Kullanıcının Ek Notu / Elindeki Malzemeler: {ekstra_not.strip()}\n"

    prompt += """
Lütfen cevabı Türkçe ve düzenli Markdown olarak ver:
1. Her gün için ayrı başlık (`### 📅 1. Gün`, `### 📅 2. Gün` ...) altında seçilen öğünleri, kısa açıklamasını ve gün sonu tahmini toplam kalorisini yaz.
2. Malzeme israfını önlemek için ortak malzemeleri akıllıca değerlendir.

Cevabın EN SONUNA tam olarak `---ALISVERIS---` satırını koy ve altına tüm plan için kategorilere ayrılmış (Sebze & Meyve, Protein & Süt, Bakliyat & Kuru Gıda, Baharat & Diğer) toplu alışveriş listesini yaz.
"""

    try:
        response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
        ham_metin = response.text or "Plan oluşturulamadı."
        plan_metni, toplu_alisveris = _alisveris_listesi_ayir(ham_metin)

        with open(HAFTALIK_PLAN_DOSYASI, "w", encoding="utf-8") as f:
            f.write(plan_metni + "\n\n## Toplu Alışveriş Listesi\n" + toplu_alisveris)

        return plan_metni, toplu_alisveris, gr.update(value=HAFTALIK_PLAN_DOSYASI, visible=True)
    except Exception as e:
        return f"Haftalık plan oluşturulurken hata oluştu: {e}", "", gr.update(visible=False)


# ----------------- HIZLI MALZEME DEĞİŞTİRİCİ -----------------
def malzeme_degistir(eksik_malzeme, yemek_baglami, diyet_kisiti):
    if client is None:
        return "⚠️ GEMINI_API_KEY ayarlı değil."
    if not eksik_malzeme or not eksik_malzeme.strip():
        return "Lütfen değiştirmek istediğiniz malzemeyi yazın (örn. `krema`, `yumurta`, `tereyağı`)."

    baglam = yemek_baglami.strip() if yemek_baglami and yemek_baglami.strip() else "Genel yemek / tarif"
    prompt = (
        "Sen deneyimli bir şefsin. Kullanıcının evinde bulunmayan malzeme için evde kolayca "
        "bulunabilecek en iyi 4 alternatifi öner:\n"
        f"- Eksik Malzeme: {eksik_malzeme.strip()}\n"
        f"- Kullanılacağı Yemek / Bağlam: {baglam}\n"
        f"- Diyet Kısıtı: {diyet_kisiti}\n\n"
        "Cevabını Türkçe Markdown formatında ver:\n"
        "1. En iyi 4 ikameyi bir Markdown tablosunda göster (`Alternatif`, `Ölçü Oranı`, `Tat / Kıvam Etkisi`).\n"
        "2. Altına bu yemek özelinde 1-2 cümlelik pratik şef tavsiyesi ekle."
    )

    try:
        response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
        return response.text or "Alternatif bulunamadı."
    except Exception as e:
        return f"Alternatifler üretilirken hata oluştu: {e}"


# ----------------- FAVORİLER / TARİF GEÇMİŞİ -----------------
def favori_seceneklerini_getir():
    favoriler = _json_oku(FAVORILER_DOSYASI, [])
    return [f"{item['id']} | {item['baslik']} ({item['tarih']})" for item in favoriler]


def favoriye_ekle(aktif_tarif, alisveris_listesi, diyet, mutfak):
    if not aktif_tarif or not aktif_tarif.strip():
        return "⚠️ Önce bir tarif üretmelisin.", gr.update()

    favoriler = _json_oku(FAVORILER_DOSYASI, [])
    yeni_id = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    baslik = _tarif_basligi_cikar(aktif_tarif)
    kayit = {
        "id": yeni_id,
        "baslik": baslik,
        "tarih": datetime.datetime.now().strftime("%d.%m.%Y %H:%M"),
        "diyet": diyet,
        "mutfak": mutfak,
        "tarif": aktif_tarif,
        "alisveris": alisveris_listesi or "",
    }
    favoriler.insert(0, kayit)
    _json_yaz(FAVORILER_DOSYASI, favoriler)

    secenekler = favori_seceneklerini_getir()
    return f"⭐ **{baslik}** favorilerine kaydedildi!", gr.update(choices=secenekler, value=secenekler[0])


def favori_goruntule(secim):
    if not secim:
        return "Görüntülemek için listeden bir favori tarif seçin.", gr.update(visible=False)

    secili_id = secim.split(" | ", 1)[0]
    favoriler = _json_oku(FAVORILER_DOSYASI, [])
    for item in favoriler:
        if item["id"] == secili_id:
            icerik = item["tarif"]
            if item.get("alisveris"):
                icerik += f"\n\n---\n### 🛒 Alışveriş Listesi\n{item['alisveris']}"
            dosya_yolu = os.path.join(VERI_KLASORU, f"favori_{secili_id}.md")
            with open(dosya_yolu, "w", encoding="utf-8") as f:
                f.write(icerik)
            return icerik, gr.update(value=dosya_yolu, visible=True)

    return "Seçili tarif bulunamadı.", gr.update(visible=False)


def favori_sil(secim):
    if not secim:
        return "Silmek için önce bir tarif seçin.", gr.update(), "Henüz bir tarif seçilmedi.", gr.update(visible=False)

    secili_id = secim.split(" | ", 1)[0]
    favoriler = _json_oku(FAVORILER_DOSYASI, [])
    yeni_liste = [item for item in favoriler if item["id"] != secili_id]
    _json_yaz(FAVORILER_DOSYASI, yeni_liste)

    secenekler = favori_seceneklerini_getir()
    yeni_deger = secenekler[0] if secenekler else None
    icerik = "Tarif favorilerden silindi."
    return "🗑️ Seçili tarif silindi.", gr.update(choices=secenekler, value=yeni_deger), icerik, gr.update(visible=False)


# ----------------- KALICI PUANLAMA VE TOPLULUK GALERİSİ -----------------
def puan_istatistik_metni():
    puanlar = _json_oku(PUANLAR_DOSYASI, [])
    if not puanlar:
        return "Henüz değerlendirme yapılmadı."
    ortalama = sum(p["puan"] for p in puanlar) / len(puanlar)
    return f"⭐ Ortalama Puan: **{ortalama:.1f} / 5** ({len(puanlar)} değerlendirme)"


def puan_kaydet(puan, aktif_tarif):
    puanlar = _json_oku(PUANLAR_DOSYASI, [])
    puanlar.append(
        {
            "puan": int(puan),
            "tarif": _tarif_basligi_cikar(aktif_tarif) if aktif_tarif else "Genel",
            "tarih": datetime.datetime.now().strftime("%d.%m.%Y %H:%M"),
        }
    )
    _json_yaz(PUANLAR_DOSYASI, puanlar)
    istatistik = puan_istatistik_metni()
    return f"**{int(puan)} Yıldız kaydedildi!** Değerlendirmen için teşekkürler. 🎉\n\n{istatistik}", istatistik


def galeri_resimlerini_getir():
    if not os.path.exists(GALERI_KLASORU):
        return []

    meta = _json_oku(GALERI_META_DOSYASI, {})
    dosya_adlari = [
        f for f in os.listdir(GALERI_KLASORU) if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
    ]
    dosya_adlari.sort(key=lambda f: os.path.getmtime(os.path.join(GALERI_KLASORU, f)), reverse=True)

    sonuc = []
    for ad in dosya_adlari:
        tam_yol = os.path.join(GALERI_KLASORU, ad)
        bilgi = meta.get(ad, {})
        yemek_adi = bilgi.get("yemek_adi") or os.path.splitext(ad)[0]
        sef_adi = bilgi.get("sef_adi") or "Anonim Şef"
        puan = bilgi.get("puan")
        yorum = bilgi.get("yorum", "")

        aciklama = f"{yemek_adi} — {sef_adi}"
        if puan:
            aciklama += f" (⭐ {puan}/5)"
        if yorum:
            aciklama += f" • {yorum}"
        sonuc.append((tam_yol, aciklama))
    return sonuc


def kendi_yemegimi_yukle(resim, yemek_adi, sef_adi, yorum, puan, aktif_tarif):
    if resim is None:
        return "⚠️ Lütfen önce yemeğinizin fotoğrafını ekleyin.", galeri_resimlerini_getir(), puan_istatistik_metni()

    zaman_damgasi = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    dosya_adi = f"yemek_{zaman_damgasi}.jpg"
    dosya_yolu = os.path.join(GALERI_KLASORU, dosya_adi)

    try:
        img = _resim_pil_cevir(resim)
        img.convert("RGB").save(dosya_yolu, "JPEG")

        meta = _json_oku(GALERI_META_DOSYASI, {})
        meta[dosya_adi] = {
            "yemek_adi": (yemek_adi or "").strip()
            or (_tarif_basligi_cikar(aktif_tarif) if aktif_tarif else "Ev Yapımı Şaheser"),
            "sef_adi": (sef_adi or "").strip() or "Anonim Şef",
            "yorum": (yorum or "").strip(),
            "puan": int(puan) if puan else 5,
            "tarih": datetime.datetime.now().strftime("%d.%m.%Y %H:%M"),
        }
        _json_yaz(GALERI_META_DOSYASI, meta)

        return (
            "Harika görünüyor! Fotoğrafınız ve notunuz Topluluk Galerisi'ne eklendi. 🎉",
            galeri_resimlerini_getir(),
            puan_istatistik_metni(),
        )
    except Exception as e:
        return f"Resim kaydedilirken hata oluştu: {e}", galeri_resimlerini_getir(), puan_istatistik_metni()


# ----------------- GRADIO ARAYÜZ (UI) -----------------
with gr.Blocks(title="🌿 Fit & Organik AI Yemek Asistanı") as demo:
    aktif_tarif_state = gr.State("")
    profil_state = gr.State(dict(VARSAYILAN_PROFIL))

    # ---------- KARŞILAMA / GİRİŞ EKRANI ----------
    with gr.Column(visible=True) as giris_ekrani:
        gr.HTML(GIRIS_BANNER_HTML)
        with gr.Group():
            giris_isim = gr.Textbox(
                label="👋 Adın Nedir?",
                placeholder="Adını yaz (örn: Ece)",
                autofocus=True,
            )
            with gr.Accordion("⚙️ Boy, Yaş, Kilo ve Cinsiyet Bilgilerin (İsteğe Bağlı)", open=True):
                with gr.Row():
                    giris_cinsiyet = gr.Dropdown(
                        choices=["Kadın", "Erkek", "Belirtmek İstemiyorum"],
                        value="Kadın",
                        label="Cinsiyet",
                    )
                    giris_yas = gr.Number(label="Yaş", value=24, minimum=12, maximum=100, precision=0)
                with gr.Row():
                    giris_boy = gr.Number(label="Boy (cm)", value=165, minimum=100, maximum=230, precision=0)
                    giris_kilo = gr.Number(label="Kilo (kg)", value=58, minimum=30, maximum=250, precision=0)
                with gr.Row():
                    giris_aktivite = gr.Dropdown(
                        choices=[
                            "Hareketsiz (Masa başı)",
                            "Hafif Aktif (Haftada 1-3 gün)",
                            "Orta Aktif (Haftada 3-5 gün)",
                            "Çok Aktif (Haftada 6-7 gün)",
                        ],
                        value="Hafif Aktif (Haftada 1-3 gün)",
                        label="Aktivite Düzeyi",
                    )
                    giris_hedef = gr.Dropdown(
                        choices=["Kilomu Korumak", "Sağlıklı Kilo Vermek", "Kas / Kilo Almak"],
                        value="Kilomu Korumak",
                        label="Hedefin",
                    )
            giris_btn = gr.Button("🚀 Başla", variant="primary")
            giris_uyari = gr.Markdown("")

    # ---------- ANA UYGULAMA ----------
    with gr.Column(visible=False) as ana_uygulama:
        hero_alani = gr.HTML(hero_html_olustur())

        with gr.Accordion("👤 Kişisel Profilim (İsim, Yaş, Boy, Kilo, Cinsiyet)", open=False):
            with gr.Row():
                profil_isim = gr.Textbox(label="İsmin", value="", placeholder="Örn: Ece")
                profil_cinsiyet = gr.Dropdown(
                    choices=["Kadın", "Erkek", "Belirtmek İstemiyorum"],
                    value="Kadın",
                    label="Cinsiyet",
                )
            with gr.Row():
                profil_yas = gr.Number(label="Yaş", value=24, minimum=12, maximum=100, precision=0)
                profil_boy = gr.Number(label="Boy (cm)", value=165, minimum=100, maximum=230, precision=0)
                profil_kilo = gr.Number(label="Kilo (kg)", value=58, minimum=30, maximum=250, precision=0)
            with gr.Row():
                profil_aktivite = gr.Dropdown(
                    choices=[
                        "Hareketsiz (Masa başı)",
                        "Hafif Aktif (Haftada 1-3 gün)",
                        "Orta Aktif (Haftada 3-5 gün)",
                        "Çok Aktif (Haftada 6-7 gün)",
                    ],
                    value="Hafif Aktif (Haftada 1-3 gün)",
                    label="Aktivite Düzeyi",
                )
                profil_hedef = gr.Dropdown(
                    choices=["Kilomu Korumak", "Sağlıklı Kilo Vermek", "Kas / Kilo Almak"],
                    value="Kilomu Korumak",
                    label="Hedefin",
                )
            profil_kaydet_btn = gr.Button("💾 Profilimi Güncelle", variant="primary")
            profil_ozet = gr.Markdown("")

        with gr.Tabs():
            # ---------- SEKME 1: TARİF OLUŞTURUCU (ADIM ADIM) ----------
            with gr.Tab("🍳 Tarif Oluşturucu"):
                gr.Markdown("### 1️⃣ Malzemelerini Gir", elem_classes=["adim-baslik"])
                malzeme_girdi = gr.Textbox(
                    label="📝 Eldeki Malzemeler",
                    placeholder="Örn: tavuk göğsü, avokado, yoğurt, kabak",
                    lines=3,
                )
                gr.Examples(
                    examples=[
                        ["avokado, yumurta, tam buğday ekmek, limon"],
                        ["tavuk göğsü, brokoli, yoğurt, sarımsak, zeytinyağı"],
                        ["kırmızı mercimek, havuç, patates, kimyon"],
                        ["yulaf, muz, kakao, fıstık ezmesi, süt"],
                    ],
                    inputs=[malzeme_girdi],
                    label="⚡ Hızlı Malzeme Örnekleri (Tek Tıkla Doldur)",
                )
                with gr.Accordion("📸 Malzeme Fotoğrafı Yükle / Çek (İsteğe Bağlı)", open=False):
                    resim_girdi = gr.Image(label="Buzdolabı veya Malzeme Fotoğrafı")

                gr.Markdown("### 2️⃣ Tercihlerini Seç ve Tarifini Üret", elem_classes=["adim-baslik"])
                with gr.Accordion("⚙️ Kişiselleştirme ve Filtreler", open=True):
                    kisi_sayisi = gr.Slider(minimum=1, maximum=8, step=1, value=2, label="👥 Kişi Sayısı")
                    with gr.Row():
                        sure_secim = gr.Dropdown(
                            choices=[
                                "Fark etmez",
                                "15 dakika (Çok Hızlı)",
                                "30 dakika",
                                "45 dakika",
                                "60+ dakika",
                            ],
                            value="30 dakika",
                            label="⏱️ Maksimum Süre",
                        )
                        diyet_secim = gr.Dropdown(
                            choices=[
                                "Standart",
                                "Fit / Düşük Kalorili",
                                "Yüksek Proteinli",
                                "Vejetaryen",
                                "Vegan",
                                "Glutensiz",
                            ],
                            value="Standart",
                            label="🥗 Diyet / Beslenme",
                        )
                    with gr.Row():
                        ogun_secim = gr.Dropdown(
                            choices=[
                                "Fark etmez",
                                "Kahvaltı",
                                "Öğle / Akşam Ana Yemek",
                                "Çorba",
                                "Salata / Meze",
                                "Tatlı",
                                "Atıştırmalık",
                            ],
                            value="Fark etmez",
                            label="🍽️ Öğün Türü",
                        )
                        mutfak_secim = gr.Dropdown(
                            choices=[
                                "Fark etmez",
                                "Türk Mutfağı",
                                "Akdeniz",
                                "İtalyan",
                                "Asya",
                                "Meksika",
                            ],
                            value="Fark etmez",
                            label="🌍 Mutfak Türü",
                        )
                    istenmeyen_girdi = gr.Textbox(
                        label="🚫 İstenmeyen / Alerjen Malzemeler (İsteğe Bağlı)",
                        placeholder="Örn: soğan, fıstık, süt ürünü",
                    )

                with gr.Row():
                    uret_btn = gr.Button("🌟 Tarif Üret", variant="primary")
                    farkli_uret_btn = gr.Button("🔄 Farklı Seçenek", variant="secondary")
                surpriz_btn = gr.Button("🎲 Bugün Ne Pişirsem? (Sürpriz Tarif)", variant="secondary")

                gr.Markdown("### 3️⃣ Hazırlanan Tarif ve İşlemler", elem_classes=["adim-baslik"])
                tarif_ciktisi = gr.Markdown(
                    value=(
                        "### 🌿 Hazır Mısın?\n"
                        "Yukarıdan malzemelerini yazabilir, hazır örneklerden birine tıklayabilir "
                        "ya da kararsızsan **🎲 Bugün Ne Pişirsem?** butonuna basabilirsin."
                    ),
                    elem_classes=["tarif-karti"],
                )

                with gr.Row():
                    favori_ekle_btn = gr.Button("⭐ Favorilere Kaydet", variant="secondary")
                    indir_btn = gr.DownloadButton("📥 İndir (.md)", visible=False)
                with gr.Row():
                    sesli_oku_btn = gr.Button("🔊 Sesli Dinle", variant="secondary")
                    ses_durdur_btn = gr.Button("⏹️ Sesi Durdur", variant="secondary")
                favori_durum = gr.Markdown("")

                with gr.Accordion("🛒 Alışveriş / Eksik Malzeme Listesi", open=False):
                    alisveris_kutusu = gr.Textbox(
                        label="Kopyalanabilir Alışveriş Listesi",
                        lines=6,
                        interactive=False,
                    )

                # --- TARİF SONRASI İŞLEM PANELİ ---
                with gr.Column(visible=False) as islem_paneli:
                    with gr.Accordion("💬 Aşçıya Sor (Tarif Hakkında Takip Sohbeti)", open=True):
                        sohbet_kutusu = gr.Chatbot(
                            label="Şef ile Sohbet",
                            height=250,
                            placeholder="Örn: Krema yerine ne kullanabilirim? Airfryer'da kaç derece olur?",
                        )
                        soru_girdi = gr.Textbox(
                            label="Sorunuz",
                            placeholder="Tarifle ilgili merak ettiğinizi yazın...",
                        )
                        sor_btn = gr.Button("💬 Soruyu Gönder", variant="primary")

                    with gr.Accordion("⭐ Tarifi Değerlendir ve Yemeğini Paylaş", open=False):
                        puan_slider = gr.Slider(
                            minimum=1, maximum=5, step=1, value=5, label="Tarifi Değerlendir (1-5 Yıldız)"
                        )
                        puan_kaydet_btn = gr.Button("⭐ Puanı Kaydet", variant="secondary")
                        puan_mesaji = gr.Markdown("")

                        with gr.Row():
                            yemek_adi_girdi = gr.Textbox(
                                label="Yemek Adı",
                                placeholder="Boş bırakırsanız tarifin adı kullanılır",
                            )
                            sef_adi_girdi = gr.Textbox(
                                label="Şef Adı",
                                placeholder="Örn: Ece",
                            )
                        yorum_girdi = gr.Textbox(
                            label="Kısa Yorumunuz",
                            placeholder="Örn: Çok pratik oldu, biraz ekstra kekik ekledim!",
                        )
                        kullanici_yemegi_girdi = gr.Image(label="Yemeğinizin Son Hali 📸")
                        kullanici_yukle_btn = gr.Button("🖼️ Galeriye Kaydet", variant="primary")
                        yukleme_mesaji = gr.Markdown("")

            # ---------- SEKME 2: HAFTALIK YEMEK PLANLAYICI (ADIM ADIM) ----------
            with gr.Tab("📅 Haftalık Planlayıcı"):
                gr.Markdown("### 1️⃣ Haftalık Plan Tercihlerin", elem_classes=["adim-baslik"])
                with gr.Row():
                    plan_gun = gr.Slider(minimum=3, maximum=7, step=1, value=5, label="📆 Gün Sayısı")
                    plan_kisi = gr.Slider(minimum=1, maximum=6, step=1, value=2, label="👥 Kişi Sayısı")
                plan_diyet = gr.Dropdown(
                    choices=[
                        "Dengeli / Standart",
                        "Fit / Kilo Verme",
                        "Yüksek Protein / Sporcu",
                        "Vejetaryen",
                        "Vegan",
                        "Glutensiz",
                        "Ekonomik & Pratik",
                    ],
                    value="Fit / Kilo Verme",
                    label="🥗 Beslenme Hedefi",
                )
                plan_ogunler = gr.CheckboxGroup(
                    choices=["Kahvaltı", "Öğle", "Akşam", "Ara Öğün"],
                    value=["Kahvaltı", "Akşam"],
                    label="🍽️ Dahil Edilecek Öğünler",
                )
                plan_not = gr.Textbox(
                    label="📝 Evdeki Malzemeler veya Özel Not (İsteğe Bağlı)",
                    placeholder="Örn: Hafta içi akşam yemekleri 25 dk'yı geçmesin, evde bol sebze ve mercimek var.",
                    lines=3,
                )
                with gr.Row():
                    plan_uret_btn = gr.Button("📅 Haftalık Plan Oluştur", variant="primary")
                    plan_indir_btn = gr.DownloadButton("📥 Planı İndir (.md)", visible=False)

                gr.Markdown("### 2️⃣ Oluşturulan Menü ve Alışveriş Listesi", elem_classes=["adim-baslik"])
                plan_ciktisi = gr.Markdown(
                    value="Yukarıdan tercihlerini seçip **📅 Haftalık Plan Oluştur** butonuna basabilirsin.",
                    elem_classes=["tarif-karti"],
                )
                with gr.Accordion("🛒 Toplu Haftalık Alışveriş Listesi", open=True):
                    plan_alisveris = gr.Textbox(
                        label="Kategorize Alışveriş Listesi",
                        lines=10,
                        interactive=False,
                    )

            # ---------- SEKME 3: HIZLI MALZEME DEĞİŞTİRİCİ (ADIM ADIM) ----------
            with gr.Tab("🔄 Malzeme Değiştirici"):
                gr.Markdown("### 1️⃣ Eksik Malzemeyi Yaz", elem_classes=["adim-baslik"])
                with gr.Row():
                    eksik_girdi = gr.Textbox(
                        label="🔍 Eksik / Değiştirilecek Malzeme",
                        placeholder="Örn: krema, yumurta, tereyağı, galeta unu",
                    )
                    yemek_baglam_girdi = gr.Textbox(
                        label="🍲 Hangi Yemekte Kullanacaksın? (İsteğe Bağlı)",
                        placeholder="Örn: makarna sosu, kek, köfte, çorba",
                    )
                ikame_diyet = gr.Dropdown(
                    choices=[
                        "Fark etmez",
                        "Daha Az Kalorili / Fit",
                        "Vegan",
                        "Sütsüz / Laktozsuz",
                        "Glutensiz",
                    ],
                    value="Fark etmez",
                    label="🥗 Diyet Kısıtı",
                )
                ikame_btn = gr.Button("🔄 Alternatifleri Bul", variant="primary")
                gr.Examples(
                    examples=[
                        ["krema", "makarna sosu"],
                        ["yumurta", "kek"],
                        ["tereyağı", "pilav"],
                        ["galeta unu", "köfte"],
                    ],
                    inputs=[eksik_girdi, yemek_baglam_girdi],
                    label="⚡ Sık Sorulanlar",
                )

                gr.Markdown("### 2️⃣ Önerilen Alternatifler ve Ölçü Oranları", elem_classes=["adim-baslik"])
                ikame_ciktisi = gr.Markdown(
                    value="Yukarıya bir malzeme yazıp **🔄 Alternatifleri Bul** butonuna tıkladığında öneriler burada görünecek.",
                    elem_classes=["tarif-karti"],
                )

            # ---------- SEKME 4: FAVORİ TARİFLERİM ----------
            with gr.Tab("⭐ Favori Tariflerim"):
                gr.Markdown("## ⭐ Kayıtlı Favori Tarifleriniz\nDaha önce beğendiğiniz tariflere buradan tekrar ulaşabilirsiniz.")
                with gr.Row():
                    favori_dropdown = gr.Dropdown(
                        choices=favori_seceneklerini_getir(),
                        label="Kayıtlı Tarifler",
                        scale=3,
                    )
                    favori_sil_btn = gr.Button("🗑️ Seçili Tarifi Sil", variant="stop", scale=1)
                favori_islem_mesaji = gr.Markdown("")
                favori_indir_btn = gr.DownloadButton("📥 Seçili Tarifi İndir (.md)", visible=False)
                favori_icerik = gr.Markdown(
                    "Görüntülemek için yukarıdan bir tarif seçin.",
                    elem_classes=["tarif-karti"],
                )

            # ---------- SEKME 5: TOPLULUK GALERİSİ ----------
            with gr.Tab("🖼️ Topluluk Galerisi"):
                gr.Markdown("## 🖼️ Topluluk Şaheserleri Galerisi\nDiğer şeflerin hazırladığı yemeklere ve yorumlarına göz atın!")
                galeri_istatistik = gr.Markdown(value=puan_istatistik_metni())
                galeri_bileseni = gr.Gallery(
                    label="Tarif Sonuçları",
                    show_label=False,
                    elem_id="galeri",
                    columns=[3],
                    rows=[2],
                    object_fit="contain",
                    height="auto",
                    value=galeri_resimlerini_getir(),
                )

    # ----------------- OLAY BAĞLAMALARI -----------------
    giris_girdileri = [
        giris_isim,
        giris_yas,
        giris_boy,
        giris_kilo,
        giris_cinsiyet,
        giris_aktivite,
        giris_hedef,
    ]
    giris_ciktilari = [
        giris_uyari,
        giris_ekrani,
        ana_uygulama,
        profil_state,
        hero_alani,
        profil_ozet,
        tarif_ciktisi,
        profil_isim,
        profil_yas,
        profil_boy,
        profil_kilo,
        profil_cinsiyet,
        profil_aktivite,
        profil_hedef,
    ]
    giris_btn.click(fn=giris_tamamla, inputs=giris_girdileri, outputs=giris_ciktilari)
    giris_isim.submit(fn=giris_tamamla, inputs=giris_girdileri, outputs=giris_ciktilari)

    profil_kaydet_btn.click(
        fn=profil_kaydet,
        inputs=[
            profil_isim,
            profil_yas,
            profil_boy,
            profil_kilo,
            profil_cinsiyet,
            profil_aktivite,
            profil_hedef,
        ],
        outputs=[profil_state, hero_alani, profil_ozet],
    )

    tarif_girdileri = [
        malzeme_girdi,
        resim_girdi,
        kisi_sayisi,
        sure_secim,
        diyet_secim,
        ogun_secim,
        mutfak_secim,
        istenmeyen_girdi,
        profil_state,
    ]
    tarif_ciktilari = [
        tarif_ciktisi,
        aktif_tarif_state,
        alisveris_kutusu,
        islem_paneli,
        sohbet_kutusu,
        indir_btn,
    ]

    uret_btn.click(fn=tarif_uret, inputs=tarif_girdileri, outputs=tarif_ciktilari)
    farkli_uret_btn.click(fn=tamamen_farkli_tarif, inputs=tarif_girdileri, outputs=tarif_ciktilari)
    surpriz_btn.click(fn=surpriz_tarif_uret, inputs=tarif_girdileri, outputs=tarif_ciktilari)

    sesli_oku_btn.click(fn=None, inputs=[aktif_tarif_state], outputs=None, js=SESLI_OKU_JS)
    ses_durdur_btn.click(fn=None, inputs=None, outputs=None, js=SES_DURDUR_JS)

    sor_btn.click(
        fn=asciya_sor,
        inputs=[soru_girdi, sohbet_kutusu, aktif_tarif_state, profil_state],
        outputs=[soru_girdi, sohbet_kutusu],
    )
    soru_girdi.submit(
        fn=asciya_sor,
        inputs=[soru_girdi, sohbet_kutusu, aktif_tarif_state, profil_state],
        outputs=[soru_girdi, sohbet_kutusu],
    )

    plan_uret_btn.click(
        fn=haftalik_plan_olustur,
        inputs=[plan_gun, plan_kisi, plan_diyet, plan_ogunler, plan_not, profil_state],
        outputs=[plan_ciktisi, plan_alisveris, plan_indir_btn],
    )

    ikame_btn.click(
        fn=malzeme_degistir,
        inputs=[eksik_girdi, yemek_baglam_girdi, ikame_diyet],
        outputs=[ikame_ciktisi],
    )
    eksik_girdi.submit(
        fn=malzeme_degistir,
        inputs=[eksik_girdi, yemek_baglam_girdi, ikame_diyet],
        outputs=[ikame_ciktisi],
    )

    favori_ekle_btn.click(
        fn=favoriye_ekle,
        inputs=[aktif_tarif_state, alisveris_kutusu, diyet_secim, mutfak_secim],
        outputs=[favori_durum, favori_dropdown],
    )
    favori_dropdown.change(
        fn=favori_goruntule,
        inputs=[favori_dropdown],
        outputs=[favori_icerik, favori_indir_btn],
    )
    favori_sil_btn.click(
        fn=favori_sil,
        inputs=[favori_dropdown],
        outputs=[favori_islem_mesaji, favori_dropdown, favori_icerik, favori_indir_btn],
    )

    puan_kaydet_btn.click(
        fn=puan_kaydet,
        inputs=[puan_slider, aktif_tarif_state],
        outputs=[puan_mesaji, galeri_istatistik],
    )

    kullanici_yukle_btn.click(
        fn=kendi_yemegimi_yukle,
        inputs=[
            kullanici_yemegi_girdi,
            yemek_adi_girdi,
            sef_adi_girdi,
            yorum_girdi,
            puan_slider,
            aktif_tarif_state,
        ],
        outputs=[yukleme_mesaji, galeri_bileseni, galeri_istatistik],
    )


# ----------------- ÇALIŞTIRMA -----------------
if __name__ == "__main__":
    print("🌿 Fit & Organik AI Yemek Asistanı başlatılıyor...", flush=True)
    if os.getenv("SPACE_ID"):
        demo.launch(theme=ORGANIC_THEME, css=CUSTOM_CSS)
    else:
        demo.launch(share=True, inbrowser=True, theme=ORGANIC_THEME, css=CUSTOM_CSS)
