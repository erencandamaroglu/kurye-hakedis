"""Versiyonlama aracı. Yalnızca standart kütüphane kullanır.

Her görevde değişen dosyaları geri alınabilir bir "versiyon" olarak saklar.
Sürüm: vANA.MODULEKLE.MODULGUNCELLE.ARAYUZ (4 hane). Programın sürümü de buradan gelir:
her kayıtta app/surum.json yenilenir.

  python versiyon/versiyon.py yedekle  <dosya...>                       # eski dosyayı düzenlemeden ÖNCE
  python versiyon/versiyon.py kaydet   "Başlık" "Açıklama" <dosya...>   # 4. hane +1
       [--modul-guncelle | --modul-ekle | --ana]                        # 3. / 2. / 1. hane +1
       [--herkes] [--detay "Kullanıcıya gösterilecek açıklama"]
  python versiyon/versiyon.py liste
  python versiyon/versiyon.py goster   <id>
  python versiyon/versiyon.py geri     <id>                             # o sürümün sonundaki duruma dön
  python versiyon/versiyon.py geri-tek <id>                             # yalnızca o sürümü geri al
  python versiyon/versiyon.py gonder   [--kuru]                         # paketle + commit + etiket + GitHub'a push

Ayrıntı: versiyon/OKU-NASIL-CALISIR.md
"""
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

BURASI = Path(__file__).resolve().parent
KOK = BURASI.parent
AYNA = BURASI / ".ayna"
INDEX = BURASI / "index.json"
PROGRAM_SURUMU = KOK / "app" / "surum.json"
# Kişisel veri ve araçların ürettiği dosyalar. Depo herkese açık olduğu için veri/ asla saklanmaz.
YASAK_KLASORLER = ("veri/", "python/", "guncelleme/", "_guncelleme/", "_indirilen/", ".git/", "versiyon/.")
YASAK_DOSYALAR = ("versiyon/index.json", "app/surum.json", "kuryehakedis.zip", "guncelleme.zip")
YASAK_UZANTILAR = (".db", ".db-wal", ".db-shm", ".db-journal", ".log", ".pyc")
ICERIK_SINIRI = 2 * 1024 * 1024         # 2 MB üstü ve ikili dosyaların yalnızca kaydı tutulur
SEVIYELER = {"--ana": 0, "--modul-ekle": 1, "--modul-guncelle": 2, "--arayuz": 3}


# ------------------------------------------------------------------ yardımcılar

def dur(mesaj: str):
    sys.exit(mesaj)


def jsonOku(yol: Path, varsayilan):
    return json.loads(yol.read_text("utf-8")) if yol.is_file() else varsayilan


def jsonYaz(yol: Path, veri) -> None:
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(json.dumps(veri, ensure_ascii=False, indent=2) + "\n", "utf-8", newline="\n")


def indexOku() -> dict:
    return jsonOku(INDEX, {"tabanVersiyon": "0.0.0.0", "sonVersiyon": None, "versiyonlar": []})


def kopyala(kaynak: Path, hedef: Path) -> None:
    hedef.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(kaynak, hedef)


def goreli(yol: str) -> str:
    """Yolu proje köküne göre normalize eder; proje dışını reddeder."""
    tam = Path(yol) if Path(yol).is_absolute() else KOK / yol
    try:
        return tam.resolve().relative_to(KOK).as_posix()
    except ValueError:
        dur(f"Proje dışındaki dosya versiyonlanamaz: {yol}")


def izinliMi(rel: str) -> bool:
    """Kişisel veri, üretilen dosyalar ve aracın kendi kayıtları saklanmaz."""
    rel = rel.lower()      # Windows'ta Veri/ ile veri/ aynı klasördür
    return not (rel.startswith(YASAK_KLASORLER) or rel in YASAK_DOSYALAR or rel.endswith(YASAK_UZANTILAR)
                or re.match(r"versiyon/v\d", rel))


def ikiliMi(yol: Path) -> bool:
    with open(yol, "rb") as f:
        return b"\0" in f.read(8000)


def parcala(vId: str) -> list[int]:
    return ([int(p) for p in vId.lstrip("vV").split(".")] + [0] * 4)[:4]


def sonrakiId(index: dict, seviye: int) -> str:
    """En yüksek sürümün istenen hanesini artırır, alt haneleri sıfırlar.
    Geri alınmış sürümlerin numarası yeniden kullanılmaz."""
    son = max([parcala(index["tabanVersiyon"])] + [parcala(v["id"]) for v in index["versiyonlar"]])
    return "v" + ".".join(str(p) for p in [*son[:seviye], son[seviye] + 1, *[0] * (3 - seviye)])


def slug(metin: str) -> str:
    metin = metin.translate(str.maketrans("çğıİöşüâÇĞÖŞÜ", "cgiiosuacgosu")).lower()
    return re.sub(r"[^a-z0-9]+", "-", metin).strip("-")[:50].strip("-") or "versiyon"


def bul(index: dict, vId: str) -> dict:
    return next((v for v in index["versiyonlar"] if v["id"] == vId), None) or dur(f"Versiyon bulunamadı: {vId}")


def indexYaz(index: dict) -> None:
    """Sürüm listesini ve programın okuduğu app/surum.json'u birlikte yazar; ikisi ayrışmasın."""
    jsonYaz(INDEX, index)
    gorunur = [{"surum": v["id"].lstrip("v"), "tarih": v["tarih"][:10], "baslik": v["baslik"], "detay": v["detay"]}
               for v in reversed(index["versiyonlar"]) if v["durum"] == "kaydedildi" and v["kullaniciGorunur"]]
    if PROGRAM_SURUMU.parent.is_dir():
        jsonYaz(PROGRAM_SURUMU, {"surum": (index["sonVersiyon"] or index["tabanVersiyon"]).lstrip("v"),
                                 "gecmis": gorunur[:50]})


def manifestOku(v: dict) -> dict:
    return jsonOku(BURASI / v["klasor"] / "manifest.json", {"dosyalar": []})


def aynayiKur(index: dict) -> None:
    """.ayna GitHub'a gitmez; yeni klonda geçerli sürümlerden yeniden oluşturulur.
    (Kurulmasaydı eski dosyalar 'insert' sanılır, 'geri' onları silerdi.)"""
    if AYNA.is_dir():
        return
    for v in index["versiyonlar"]:
        if v["durum"] != "kaydedildi":
            continue
        for d in manifestOku(v)["dosyalar"]:
            if d["islem"] == "delete":
                (AYNA / d["dosya"]).unlink(missing_ok=True)
            elif d["sonraki"]:
                kopyala(BURASI / v["klasor"] / d["sonraki"], AYNA / d["dosya"])
            elif (KOK / d["dosya"]).is_file():
                kopyala(KOK / d["dosya"], AYNA / d["dosya"])
    AYNA.mkdir(exist_ok=True)


# ------------------------------------------------------------------ komutlar

def komutYedekle(args: list[str]) -> None:
    if not args:
        dur("Kullanım: yedekle <dosya...>")
    for rel in map(goreli, args):
        if not izinliMi(rel):
            print(f"  ! atlandı: {rel}")
        elif (KOK / rel).is_file():
            kopyala(KOK / rel, AYNA / rel)
            print(f"  + aynaya alındı: {rel}")
        else:
            print(f"  ! dosya yok, yeni sayılacak: {rel}")


def komutKaydet(args: list[str]) -> None:
    herkes, detay, seviye, kalan = False, "", 3, []
    it = iter(args)
    for a in it:
        if a == "--herkes":
            herkes = True
        elif a == "--detay":
            detay = next(it, "")
            herkes = True
        elif a in SEVIYELER:
            seviye = SEVIYELER[a]
        elif a.startswith("--"):
            dur(f"Bilinmeyen bayrak: {a}")
        else:
            kalan.append(a)
    if len(kalan) < 3 or not kalan[0]:
        dur('Kullanım: kaydet "Başlık" "Açıklama" <dosya...> [--modul-guncelle|--modul-ekle|--ana] [--detay "..."]')
    baslik, aciklama, *dosyalar = kalan

    index = indexOku()
    vId = sonrakiId(index, seviye)
    klasor = f"{vId}-{slug(baslik)}"
    kayitlar = []
    for rel in dict.fromkeys(map(goreli, dosyalar)):
        simdiki, ayna = KOK / rel, AYNA / rel
        varSonra, varOnce = simdiki.is_file(), ayna.is_file()
        if not izinliMi(rel) or not (varSonra or varOnce):
            print(f"  ! atlandı: {rel}")
            continue
        if varSonra and varOnce and simdiki.read_bytes() == ayna.read_bytes():
            print(f"  = değişmemiş, atlandı: {rel}")
            continue
        islem = "delete" if not varSonra else "update" if varOnce else "insert"
        sakla = not any(y.stat().st_size > ICERIK_SINIRI or ikiliMi(y)
                        for y, var in ((simdiki, varSonra), (ayna, varOnce)) if var)
        kayit = {"dosya": rel, "islem": islem, "onceki": None, "sonraki": None,
                 "boyut": simdiki.stat().st_size if varSonra else 0, "icerikSaklandi": sakla}
        if sakla:
            for ad, kaynak, var in (("onceki", ayna, varOnce), ("sonraki", simdiki, varSonra)):
                if var:
                    kayit[ad] = f"{ad}/{rel}"
                    kopyala(kaynak, BURASI / klasor / ad / rel)
        kayitlar.append(kayit)
        if varSonra:
            kopyala(simdiki, ayna)
        else:
            ayna.unlink()
    if not kayitlar:
        dur("Kaydedilecek değişiklik bulunamadı.")

    ortak = {"id": vId, "klasor": klasor, "baslik": baslik, "kullaniciGorunur": herkes, "detay": detay,
             "tarih": f"{datetime.now():%Y-%m-%d %H:%M:%S}", "durum": "kaydedildi", "gonderildi": False}
    jsonYaz(BURASI / klasor / "manifest.json",
            ortak | {"aciklama": aciklama, "oncekiVersiyon": index["sonVersiyon"], "dosyalar": kayitlar})
    index["versiyonlar"].append(ortak | {"dosyaSayisi": len(kayitlar)})
    index["sonVersiyon"] = vId
    indexYaz(index)
    sayac = {i: sum(k["islem"] == i for k in kayitlar) for i in ("insert", "update", "delete")}
    print(f"✓ {vId} kaydedildi: {baslik}\n  {sayac['insert']} yeni, {sayac['update']} güncelleme, {sayac['delete']} silme")


def komutListe(_) -> None:
    index = indexOku()
    for v in index["versiyonlar"]:
        isaret = ("↑" if v["gonderildi"] else " ") + ("*" if v["kullaniciGorunur"] else " ")
        print(f"{v['id']:<12}{v['tarih']:<21}{v['dosyaSayisi']:>4}  {v['durum']:<13}{isaret} {v['baslik']}")
    print(f"\nson versiyon: {index['sonVersiyon'] or '-'}   (↑ GitHub'a gönderildi, * kullanıcıya görünür)")


def komutGoster(args: list[str]) -> None:
    v = bul(indexOku(), args[0] if args else dur("Kullanım: goster <id>"))
    m = manifestOku(v)
    print(f"{v['id']}  ({v['durum']})\n{m['baslik']}\n{m['aciklama']}\n{m['tarih']}\n")
    for d in m["dosyalar"]:
        print(f"  [{d['islem']:<6}] {d['dosya']}" + ("" if d["icerikSaklandi"] else "  (içerik saklanmadı)"))


def _guvenlikYedegi(versiyonlar: list[dict]) -> None:
    hedef = BURASI / ".geri-yedek" / f"{datetime.now():%Y%m%d-%H%M%S}"
    for v in versiyonlar:
        for d in manifestOku(v)["dosyalar"]:
            if (KOK / d["dosya"]).is_file():
                kopyala(KOK / d["dosya"], hedef / d["dosya"])
    print(f"Güvenlik yedeği: {hedef.relative_to(KOK).as_posix()}")


def _geriAl(v: dict) -> None:
    print(f"\n» {v['id']} — {v['baslik']}")
    for d in manifestOku(v)["dosyalar"]:
        rel = d["dosya"]
        if d["islem"] == "insert":
            (KOK / rel).unlink(missing_ok=True)
            (AYNA / rel).unlink(missing_ok=True)
            print(f"  - silindi: {rel}")
        elif d["onceki"]:
            kopyala(BURASI / v["klasor"] / d["onceki"], KOK / rel)
            kopyala(BURASI / v["klasor"] / d["onceki"], AYNA / rel)
            print(f"  ↩ geri yüklendi: {rel}")
        else:
            print(f"  ! içerik saklanmadığı için geri yüklenemedi: {rel}")
    v["durum"] = "geri-alindi"
    m = manifestOku(v)
    m["durum"] = "geri-alindi"
    jsonYaz(BURASI / v["klasor"] / "manifest.json", m)


def komutGeri(args: list[str]) -> None:
    index = indexOku()
    hedef = bul(index, args[0] if args else dur("Kullanım: geri <id>"))
    if hedef["durum"] != "kaydedildi":
        dur(f"{hedef['id']} daha önce geri alınmış; geçerli bir sürüm seçin.")
    konum = index["versiyonlar"].index(hedef)
    sonrakiler = [v for v in index["versiyonlar"][konum + 1:] if v["durum"] == "kaydedildi"]
    if not sonrakiler:
        print(f"{hedef['id']} zaten en güncel durum.")
        return
    _guvenlikYedegi(sonrakiler)
    for v in reversed(sonrakiler):
        _geriAl(v)
    index["sonVersiyon"] = hedef["id"]
    indexYaz(index)
    print(f"\n✓ Proje {hedef['id']} durumuna döndürüldü.")


def komutGeriTek(args: list[str]) -> None:
    index = indexOku()
    v = bul(index, args[0] if args else dur("Kullanım: geri-tek <id>"))
    if v["durum"] != "kaydedildi":
        dur(f"{v['id']} zaten geri alınmış.")
    if v is index["versiyonlar"][0]:
        dur(f"{v['id']} ilk sürüm; geri alınırsa bütün proje dosyaları silinir.")
    if index["sonVersiyon"] != v["id"]:
        print("  ! En güncel sürüm değil; aynı dosyalardaki sonraki değişiklikler de kaybolur (yedeği alınıyor).")
    _guvenlikYedegi([v])
    _geriAl(v)
    kalan = [x for x in index["versiyonlar"] if x["durum"] == "kaydedildi"]
    index["sonVersiyon"] = kalan[-1]["id"] if kalan else None
    indexYaz(index)
    print(f"\n✓ {v['id']} geri alındı.")


def _git(*args: str, sessiz: bool = False) -> str:
    s = subprocess.run(["git", *args], cwd=KOK, capture_output=True, text=True, encoding="utf-8")
    if s.returncode and not sessiz:
        dur(f"git {' '.join(args)} başarısız:\n{s.stderr.strip()}")
    return s.stdout.strip() if not s.returncode else ""


def komutGonder(args: list[str]) -> None:
    """Gönderilmemiş sürümleri paketler, tek commit yapar, son sürümü etiketler ve push eder.
    Kullanıcılardaki Güncelle düğmesi yeni sürümü bundan sonra görür."""
    index = indexOku()
    bekleyen = [v for v in index["versiyonlar"] if not v["gonderildi"] and v["durum"] == "kaydedildi"]
    if not bekleyen:
        dur("Gönderilecek yeni sürüm yok.")
    if not _git("remote", "get-url", "origin", sessiz=True):
        dur("GitHub deposu bağlı değil: git remote add origin https://github.com/KULLANICI/DEPO.git")
    son = index["sonVersiyon"]
    mesaj = f"{son}: {bekleyen[-1]['baslik']}\n\n" + "\n".join(f"- {v['id']} {v['baslik']}" for v in bekleyen)
    dal = _git("symbolic-ref", "--short", "HEAD")
    print(f"Depo : {_git('remote', 'get-url', 'origin')}\nDal  : {dal}\nEtiket: {son}\n\n{mesaj}\n")
    if "--kuru" in args:
        print(_git("add", "--all", "--dry-run") or "(commit'lenecek dosya yok)")
        return
    paketle = subprocess.run([sys.executable, str(KOK / "paketle.py")], cwd=KOK)
    if paketle.returncode:
        dur("Paketleme başarısız; hiçbir şey gönderilmedi.")
    _git("add", "--all")
    yasak = [d for d in _git("diff", "--cached", "--name-only", "-z").split("\0")
             if d.lower().startswith(("veri/", "python/")) or d.lower().endswith((".db", ".log"))]
    if yasak:
        _git("rm", "-r", "--cached", "-q", "--", *yasak)
        dur("Gönderim durduruldu, kişisel veri olabilecek dosyalar var: " + ", ".join(yasak))
    for v in bekleyen:
        v["gonderildi"] = True
    jsonYaz(INDEX, index)
    _git("add", "--", "versiyon/index.json")
    _git("commit", "-m", mesaj)
    _git("tag", son)
    _git("push", "origin", dal, son)
    print(f"✓ {son} GitHub'a gönderildi.")


KOMUTLAR = {"yedekle": komutYedekle, "kaydet": komutKaydet, "liste": komutListe, "goster": komutGoster,
            "geri": komutGeri, "geri-tek": komutGeriTek, "gonder": komutGonder}

if __name__ == "__main__":
    for akis in (sys.stdout, sys.stderr):
        akis.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2 or sys.argv[1] not in KOMUTLAR:
        dur(__doc__)
    aynayiKur(indexOku())
    KOMUTLAR[sys.argv[1]](sys.argv[2:])
