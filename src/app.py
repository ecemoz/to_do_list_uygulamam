from typing import List, Dict
import os, sys, time, json, random, datetime

PROJE_KOKU = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_KLASORU = os.path.join(PROJE_KOKU, "data")
BACKUP_KLASORU = os.path.join(DATA_KLASORU, "backup")
os.makedirs(DATA_KLASORU, exist_ok=True)
os.makedirs(BACKUP_KLASORU, exist_ok=True)

DOSYA_JSON = os.path.join(DATA_KLASORU, "gorevler.json")
DOSYA_TXT = os.path.join(DATA_KLASORU, "gorevler.txt")
DOSYA_QUOTES = os.path.join(DATA_KLASORU, "quotes.txt")
DOSYA_CONFIG = os.path.join(DATA_KLASORU, "config.json")

RENKLER = {
    "mor_pembe": {"A":"\033[95m","B":"\033[38;5;206m","U":"\033[91m","S":"\033[0m"},
    "mavi_beyaz": {"A":"\033[94m","B":"\033[97m","U":"\033[91m","S":"\033[0m"},
    "yesil_siyah": {"A":"\033[92m","B":"\033[90m","U":"\033[91m","S":"\033[0m"}
}

def oku_config() -> Dict:
    if os.path.exists(DOSYA_CONFIG):
        try:
            with open(DOSYA_CONFIG,"r",encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}
    return {}

def yaz_config(cfg: Dict) -> None:
    try:
        with open(DOSYA_CONFIG,"w",encoding="utf-8") as f:
            json.dump(cfg,f,ensure_ascii=False,indent=2)
    except:
        pass

def renk_takimi() -> Dict[str,str]:
    cfg = oku_config()
    tema = cfg.get("tema","mor_pembe")
    return RENKLER.get(tema, RENKLER["mor_pembe"])

def tema_sec():
    R = renk_takimi()
    A,B,U,S = R["A"],R["B"],R["U"],R["S"]
    print(f"{A}Tema Seçimi{S}")
    print("1. Mor & Pembe")
    print("2. Mavi & Beyaz")
    print("3. Yesil & Siyah")
    secim = input("Seçiminiz (1-3): ").strip()
    tema = "mor_pembe" if secim=="1" else "mavi_beyaz" if secim=="2" else "yesil_siyah" if secim=="3" else "mor_pembe"
    cfg = oku_config(); cfg["tema"]=tema; yaz_config(cfg)
    print()

def satir_satir_yaz(metin: str, renk: str, hiz: float):
    for ch in metin:
        sys.stdout.write(f"{renk}{ch}\033[0m")
        sys.stdout.flush()
        time.sleep(hiz)
    print()

def baslik():
    R = renk_takimi()
    A,B,U,S = R["A"],R["B"],R["U"],R["S"]
    print(f"\n{A}{'='*42}{S}")
    satir_satir_yaz("           GÖREV YÖNETİM SİSTEMİ", B, 0.04)
    print(f"{A}{'='*42}{S}\n")

def temizle():
    os.system('cls' if os.name=='nt' else 'clear')

def motivasyon():
    if not os.path.exists(DOSYA_QUOTES):
        return
    try:
        with open(DOSYA_QUOTES,"r",encoding="utf-8") as f:
            satirlar = [s.strip() for s in f if s.strip()]
        if satirlar:
            mesaj = random.choice(satirlar)
            R = renk_takimi()
            print(f"{R['B']}{mesaj}{R['S']}\n")
    except:
        pass

def bugun_iso():
    return datetime.date.today().isoformat()

def oku_json() -> List[Dict]:
    if os.path.exists(DOSYA_JSON):
        try:
            with open(DOSYA_JSON,"r",encoding="utf-8") as f:
                d = json.load(f)
            if isinstance(d,list):
                return d
        except:
            return []
    if os.path.exists(DOSYA_TXT):
        try:
            with open(DOSYA_TXT,"r",encoding="utf-8") as f:
                satirlar = [s.strip() for s in f if s.strip()]
            return [{"metin":s,"durum":"aktif","tarih":bugun_iso()} for s in satirlar]
        except:
            return []
    return []

def ayna_txt(gorevler: List[Dict]):
    try:
        with open(DOSYA_TXT,"w",encoding="utf-8") as f:
            for g in gorevler:
                f.write(g.get("metin","")+"\n")
    except:
        pass

def yedekle(gorevler: List[Dict]):
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    p_json = os.path.join(BACKUP_KLASORU, f"gorevler_{ts}.json")
    p_txt = os.path.join(BACKUP_KLASORU, f"gorevler_{ts}.txt")
    try:
        with open(p_json,"w",encoding="utf-8") as f:
            json.dump(gorevler,f,ensure_ascii=False,indent=2)
        with open(p_txt,"w",encoding="utf-8") as f:
            for g in gorevler:
                f.write(g.get("metin","")+"\n")
    except:
        pass

def kaydet(gorevler: List[Dict]):
    try:
        with open(DOSYA_JSON,"w",encoding="utf-8") as f:
            json.dump(gorevler,f,ensure_ascii=False,indent=2)
        ayna_txt(gorevler)
        yedekle(gorevler)
        R = renk_takimi()
        print(f"{R['B']}Kaydedildi.{R['S']}\n")
    except Exception as e:
        R = renk_takimi()
        print(f"{R['U']}Kaydetme hatası: {e}{R['S']}\n")

def ilerleme_yuzde(gorevler: List[Dict]) -> float:
    if not gorevler:
        return 0.0
    tamam = sum(1 for g in gorevler if g.get("durum")=="tamamlandi")
    return round(100.0 * tamam / len(gorevler), 1)

def ilerleme_cubugu(gorevler: List[Dict]):
    R = renk_takimi()
    yuzde = ilerleme_yuzde(gorevler)
    dolu = int(yuzde//5)
    bos = 20 - dolu
    bar = "[" + ("#"*dolu) + ("-"*bos) + f"] {yuzde}%"
    print(f"{R['A']}{bar}{R['S']}\n")

def liste_yaz(gorevler: List[Dict]):
    R = renk_takimi()
    if not gorevler:
        print(f"{R['U']}Henüz görev yok.{R['S']}\n"); return
    print(f"{R['A']}{'-'*36}\n{' GÖREV LİSTESİ':<36}\n{'-'*36}{R['S']}")
    for i,g in enumerate(gorevler, start=1):
        durum = g.get("durum","aktif")
        tarih = g.get("tarih","")
        metin = g.get("metin","")
        renk_ad = "B" if durum=="aktif" else "A"
        print(f"{R[renk_ad]}{i:>2}.{R['S']} {metin}  ({tarih}, {durum})")
        time.sleep(0.04)
    print(f"{R['A']}{'-'*36}{R['S']}\n")

def yeni_gorev(gorevler: List[Dict]):
    R = renk_takimi()
    metin = input("Yeni görev: ").strip()
    if not metin:
        print(f"{R['U']}Boş görev eklenemez.{R['S']}\n"); return
    gorevler.append({"metin":metin,"durum":"aktif","tarih":bugun_iso()})
    kaydet(gorevler)
    ipuclari = [
        "Büyük işleri küçük parçalara bölmeyi deneyin.",
        "Önce başlık atın, sonra detayları doldurun.",
        "Zaman kutulama ile 25 dakikalık odak çalışmaları yapın.",
        "Önceliği belirleyin: acil mi önemli mi."
    ]
    print(f"{R['B']}{random.choice(ipuclari)}{R['S']}\n")

def duzenle(gorevler: List[Dict]):
    R = renk_takimi()
    if not gorevler:
        print(f"{R['U']}Düzenlenecek görev yok.{R['S']}\n"); return
    liste_yaz(gorevler)
    s = input("Numara: ").strip()
    if not s.isdigit(): print(f"{R['U']}Geçersiz giriş.{R['S']}\n"); return
    i = int(s)
    if not (1 <= i <= len(gorevler)): print(f"{R['U']}Geçersiz numara.{R['S']}\n"); return
    yeni = input("Yeni metin: ").strip()
    if not yeni: print(f"{R['U']}Boş metin geçersizdir.{R['S']}\n"); return
    gorevler[i-1]["metin"] = yeni
    kaydet(gorevler)

def sil(gorevler: List[Dict]):
    R = renk_takimi()
    if not gorevler:
        print(f"{R['U']}Silinecek görev yok.{R['S']}\n"); return
    liste_yaz(gorevler)
    s = input("Numara: ").strip()
    if not s.isdigit(): print(f"{R['U']}Geçersiz giriş.{R['S']}\n"); return
    i = int(s)
    if not (1 <= i <= len(gorevler)): print(f"{R['U']}Geçersiz numara.{R['S']}\n"); return
    silinen = gorevler.pop(i-1)
    kaydet(gorevler)
    print(f"{R['B']}Silindi: {silinen.get('metin','')}{R['S']}\n")

def tamamla(gorevler: List[Dict]):
    R = renk_takimi()
    if not gorevler:
        print(f"{R['U']}Tamamlanacak görev yok.{R['S']}\n"); return
    liste_yaz(gorevler)
    s = input("Numara: ").strip()
    if not s.isdigit(): print(f"{R['U']}Geçersiz giriş.{R['S']}\n"); return
    i = int(s)
    if not (1 <= i <= len(gorevler)): print(f"{R['U']}Geçersiz numara.{R['S']}\n"); return
    gorevler[i-1]["durum"] = "tamamlandi"
    kaydet(gorevler)

def menu():
    R = renk_takimi()
    print(f"{R['B']}1{R['S']} Görevleri Listele")
    print(f"{R['B']}2{R['S']} Yeni Görev Ekle")
    print(f"{R['B']}3{R['S']} Görev Düzenle")
    print(f"{R['B']}4{R['S']} Görev Sil")
    print(f"{R['B']}5{R['S']} Görev Tamamla")
    print(f"{R['B']}6{R['S']} Tema Değiştir")
    print(f"{R['B']}7{R['S']} Çıkış\n")

if __name__ == "__main__":
    temizle()
    baslik()
    motivasyon()
    gorevler = oku_json()
    while True:
        ilerleme_cubugu(gorevler)
        menu()
        secim = input("Seçiminiz (1-7): ").strip()
        if secim == "1":
            temizle(); baslik(); liste_yaz(gorevler)
        elif secim == "2":
            yeni_gorev(gorevler)
        elif secim == "3":
            duzenle(gorevler)
        elif secim == "4":
            sil(gorevler)
        elif secim == "5":
            tamamla(gorevler)
        elif secim == "6":
            tema_sec(); temizle(); baslik()
        elif secim == "7":
            R = renk_takimi()
            print(f"{R['A']}Çıkılıyor...{R['S']}")
            kaydet(gorevler)
            break
        else:
            R = renk_takimi()
            print(f"{R['U']}Geçersiz seçim.{R['S']}\n")

