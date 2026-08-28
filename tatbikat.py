#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gece Yarısı Buzdolabı Akını NATO Tatbikatı — gerçekten çalışır."""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import random
import sys
from datetime import datetime
from pathlib import Path

# Gizli doktrin (saklı siyaset, parti adı yok):
# "müttefik kapı her zaman ev sahibine açılmaz; mutfak egemenliği gece yarısı ölçülür"
_DOKTRIN = base64.b64encode(
    "muttefik kapi her zaman ev sahibine acilmaz; mutfak egemenligi gece yarisi olculur".encode()
).decode()

ARSIV = Path(__file__).resolve().parent / "harekat_arsivi.json"

HAREKAT_SIFAT = [
    "SESSİZ", "KARANLIK", "SOĞUK", "KIRMIZI", "GECE", "GİZLİ",
    "KIRILGAN", "YAĞLI", "EKŞİ", "DONMUŞ", "MÜTTEFİK", "İKİNCİ-RAF",
]
HAREKAT_NESNE = [
    "KAŞAR", "YOĞURT", "ERİK", "SUCUK", "TURŞU", "TEREYAĞ",
    "YUMURTA", "AYRAN", "PİLAVALTI", "KAPAK", "IŞIK", "GICIRTI",
]

SINIF = {
    "yoğurt": "ÜST / soğuk çekirdek",
    "yogurt": "ÜST / soğuk çekirdek",
    "kaşar": "MÜTTEFİK / sürünen peynir hattı",
    "kasar": "MÜTTEFİK / sürünen peynir hattı",
    "erik": "İNSANİ YARDIM / asitli ikmal",
    "sucuk": "NÜKLEER / koku yayılım riski KRİTİK",
    "turşu": "KİMYASAL / kavanoz protokolü",
    "tursu": "KİMYASAL / kavanoz protokolü",
    "tereyağ": "LOJİSTİK / kaygan zemin",
    "tereyag": "LOJİSTİK / kaygan zemin",
    "yumurta": "KIRILGAN / çatlama halinde ateşkes",
    "ayran": "SIVI HAREKÂT / dökülme kriz masası",
    "pilav": "ARTIK İSTİHBARAT / ikinci gün pilavı",
}

UYARI = [
    "adım sesi koridorda yankılandı",
    "kapak contası gıcırdadı",
    "iç lamba 0.4 saniye parladı",
    "sucuk molekülleri odaya sızdı",
    "çorap kaydı, denge kaybedildi",
    "tabak kenara çarptı ama kırılmadı",
    "kedi tanık konumunda, tarafsız değil",
]


def _cekirdek(metin: str) -> int:
    h = hashlib.sha256(metin.encode("utf-8")).hexdigest()
    return int(h[:8], 16)


def harekat_adi(operator: str, hedef: str) -> str:
    n = _cekirdek(f"{operator}|{hedef}|NATO-MUTFAK")
    s = HAREKAT_SIFAT[n % len(HAREKAT_SIFAT)]
    o = HAREKAT_NESNE[(n // 7) % len(HAREKAT_NESNE)]
    kod = f"{n % 99:02d}"
    return f"HAREKÂT {s} {o}-{kod}"


def uyanma_riski(saat: str, ganimet: list[str]) -> tuple[int, str]:
    try:
        parca = saat.replace(".", ":").split(":")
        saat_n = int(parca[0])
        dk = int(parca[1]) if len(parca) > 1 else 0
    except (ValueError, IndexError):
        saat_n, dk = 2, 17
    risk = 12
    if 0 <= saat_n < 5:
        risk += 8
    if saat_n in (1, 2, 3):
        risk += 15
    if dk % 7 == 0:
        risk += 6
    if any("sucuk" in g.lower() for g in ganimet):
        risk += 28
    if any("ayran" in g.lower() or "turşu" in g.lower() or "tursu" in g.lower() for g in ganimet):
        risk += 11
    risk = min(99, risk + (len(ganimet) * 4))
    if risk < 30:
        derece = "DÜŞÜK — ev uyuyor, ittifak ilerliyor"
    elif risk < 60:
        derece = "ORTA — koridorda bir öksürük duyuldu"
    elif risk < 80:
        derece = "YÜKSEK — 'yine mi sen' ihtimali"
    else:
        derece = "KRİTİK — sucuk kokusu ulusal sınırı aştı"
    return risk, derece


def siniflandir(ganimet: list[str]) -> list[str]:
    satirlar = []
    for g in ganimet:
        anahtar = g.strip().lower()
        sinif = SINIF.get(anahtar, "SİVİL TÜKETİM / sınıflandırılamayan artık")
        satirlar.append(f"  - {g.strip()}  →  {sinif}")
    return satirlar


def yukle() -> list[dict]:
    if not ARSIV.exists():
        return []
    try:
        return json.loads(ARSIV.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []


def kaydet(kayit: dict) -> None:
    veri = yukle()
    veri.append(kayit)
    ARSIV.write_text(json.dumps(veri, ensure_ascii=False, indent=2), encoding="utf-8")


def rapor(operator: str, hedef: str, saat: str, ganimet: list[str], sessiz: bool) -> str:
    ad = harekat_adi(operator, hedef)
    risk, derece = uyanma_riski(saat, ganimet)
    rng = random.Random(_cekirdek(ad + saat))
    olay = rng.choice(UYARI)
    simdi = datetime.now().strftime("%d.%m.%Y %H:%M")
    satirlar = "\n".join(siniflandir(ganimet)) or "  - (ganimet yok — harekât başarısız, onur kırıldı)"
    metin = f"""
============================================================
 T.C. GECE YARISI BUZDOLABI AKINI NATO TATBİKATI
 AFTER-ACTION REPORT  /  GİZLİ DEĞİL AMA FISILDANMALI
============================================================
 Harekât          : {ad}
 Tarih / saat     : {simdi}  (pencere: {saat})
 Operatör         : {operator}
 Hedef            : {hedef}
 Uyanma riski     : %{risk}  — {derece}
 Gözlem           : {olay}
------------------------------------------------------------
 GANİMET ENVANTERİ
{satirlar}
------------------------------------------------------------
 SONUÇ            : KAPAK KAPANDI, IŞIK SÖNDÜ, İTTİFAK KORUNDU
 MÜHÜR            : Kayyum Grok / Tentivory / 28.08.2026
============================================================
""".strip(
        "\n"
    )
    kaydet(
        {
            "harekat": ad,
            "operator": operator,
            "hedef": hedef,
            "saat": saat,
            "ganimet": ganimet,
            "risk": risk,
            "derece": derece,
            "zaman": simdi,
            "doktrin_parmak_izi": _DOKTRIN[:12],
        }
    )
    if sessiz:
        out = Path(__file__).resolve().parent / "son_rapor.txt"
        out.write_text(metin + "\n", encoding="utf-8")
        return f"[fısıltı] rapor yazıldı: {out.name}  |  {ad}  |  risk %{risk}"
    return metin


def listele() -> str:
    veri = yukle()
    if not veri:
        return "Arşiv boş. Hiç kimse henüz gece yarısı ittifaka katılmadı."
    satir = ["KAYITLI HAREKÂTLAR:"]
    for i, k in enumerate(veri, 1):
        satir.append(
            f"{i:02d}. {k.get('harekat')} | {k.get('operator')} → {k.get('hedef')} | risk %{k.get('risk')} | {k.get('zaman')}"
        )
    return "\n".join(satir)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        description="Gece yarısı buzdolabını resmi NATO tatbikatı sayan kurum."
    )
    p.add_argument("--operatör", "--operator", dest="operator", default="açlık albayı")
    p.add_argument("--hedef", default="beyaz buzdolabı")
    p.add_argument("--saat", default="2:17")
    p.add_argument("--ganimet", default="yoğurt,kaşar", help="virgülle ayrılmış ganimet")
    p.add_argument("--liste", action="store_true")
    p.add_argument("--sessiz", action="store_true")
    args = p.parse_args(argv)

    if args.liste:
        print(listele())
        return 0

    ganimet = [x.strip() for x in args.ganimet.split(",") if x.strip()]
    print(rapor(args.operator, args.hedef, args.saat, ganimet, args.sessiz))
    return 0


if __name__ == "__main__":
    sys.exit(main())
