from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Urun:
    id: int
    ad: str
    fiyat: float
    stok_adedi: int

    def stok_yeterli_mi(self, adet: int) -> bool:
        return adet > 0 and self.stok_adedi >= adet

    def stok_guncelle(self, miktar: int) -> None:
        # Pozitif miktar ekler (iade), negatif miktar düşer (satış)
        if self.stok_adedi + miktar < 0:
            raise ValueError(f"Stok negatife düşemez: {self.ad}")
        self.stok_adedi += miktar


@dataclass
class SiparisKalemi:
    id: int
    urun: Urun
    adet: int
    birim_fiyat: float

    def ara_toplam(self) -> float:
        return self.adet * self.birim_fiyat


@dataclass
class Siparis:
    id: int
    kullanici_eposta: str
    kalemler: list[SiparisKalemi] = field(default_factory=list)
    tarih: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    durum: str = "Hazırlanıyor"

    @property
    def toplam_tutar(self) -> float:
        return sum(k.ara_toplam() for k in self.kalemler)

    def iptal_et(self) -> tuple[bool, str]:
        if self.durum != "Hazırlanıyor":
            return False, f"Hata: '{self.durum}' durumundaki sipariş iptal edilemez."
        self.durum = "İptal Edildi"
        return True, "Sipariş iptal edildi."


class OdemeServisi:
    def odeme_al(self, tutar: float, kart_gecerli: bool = True) -> tuple[bool, str]:
        if tutar <= 0:
            return False, "Geçersiz tutar."
        if not kart_gecerli:
            return False, "Ödeme Reddedildi."
        return True, "Ödeme Onaylandı."


class SiparisSistemi:
    def __init__(self) -> None:
        self.urunler: dict[int, Urun] = {}
        self.siparisler: dict[int, Siparis] = {}
        self.odeme_servisi = OdemeServisi()
        self._siparis_sayaci = 100

    def urun_ekle(self, urun: Urun) -> None:
        self.urunler[urun.id] = urun

    def fiyat_guncelle(self, urun_id: int, yeni_fiyat: float) -> tuple[bool, str]:
        # FG-03: Fiyat 0'dan büyük olmalı
        if yeni_fiyat <= 0:
            return False, "FG-03 Hata: Ürün fiyatı 0'dan büyük olmalıdır."
        urun = self.urunler[urun_id]
        urun.fiyat = yeni_fiyat
        return True, f"Fiyat güncellendi: {urun.ad} -> {yeni_fiyat:.2f} TL"

    def siparis_olustur(
        self, kullanici_eposta: str, sepet: list[tuple[int, int]], kart_gecerli: bool = True
    ) -> tuple[bool, str, Siparis | None]:
        # FG-01 / FG-02: Önce tüm kalemler için stok kontrolü
        eksikler = []
        for urun_id, adet in sepet:
            urun = self.urunler[urun_id]
            if not urun.stok_yeterli_mi(adet):
                eksikler.append(f"{urun.ad} (istenen: {adet}, stok: {urun.stok_adedi})")

        if eksikler:
            return False, "FG-02 Hata: Yetersiz stok -> " + ", ".join(eksikler), None

        kalemler = [
            SiparisKalemi(
                id=i + 1,
                urun=self.urunler[urun_id],
                adet=adet,
                birim_fiyat=self.urunler[urun_id].fiyat,
            )
            for i, (urun_id, adet) in enumerate(sepet)
        ]
        toplam = sum(k.ara_toplam() for k in kalemler)

        # Ödeme onayı
        odeme_ok, odeme_mesaj = self.odeme_servisi.odeme_al(toplam, kart_gecerli=kart_gecerli)
        if not odeme_ok:
            return False, f"Hata: {odeme_mesaj}, sipariş iptal edildi.", None

        # Ödeme onaylandıktan sonra stok düş
        for kalem in kalemler:
            kalem.urun.stok_guncelle(-kalem.adet)

        self._siparis_sayaci += 1
        siparis = Siparis(id=self._siparis_sayaci, kullanici_eposta=kullanici_eposta, kalemler=kalemler)
        self.siparisler[siparis.id] = siparis
        return True, f"FG-01 Başarılı: Sipariş #{siparis.id} oluşturuldu ({toplam:.2f} TL).", siparis

    def siparis_iptal_et(self, siparis_id: int) -> tuple[bool, str]:
        # FG-04: Sadece "Hazırlanıyor" iptal edilir ve stok iade edilir
        siparis = self.siparisler.get(siparis_id)
        if not siparis:
            return False, "Sipariş bulunamadı."

        ok, mesaj = siparis.iptal_et()
        if not ok:
            return False, f"FG-04 {mesaj}"

        for kalem in siparis.kalemler:
            kalem.urun.stok_guncelle(kalem.adet)
        return True, "FG-04 Başarılı: Sipariş iptal edildi ve stoklar geri eklendi."


def demo_calistir() -> None:
    sistem = SiparisSistemi()
    sistem.urun_ekle(Urun(1, "Keten Gömlek", 950.0, stok_adedi=5))
    sistem.urun_ekle(Urun(2, "Saten Şal", 320.0, stok_adedi=2))

    print("--- 1) Hatalı fiyat güncelleme (FG-03) ---")
    print(sistem.fiyat_guncelle(1, 0))
    print(sistem.fiyat_guncelle(1, 1000.0))

    print("\n--- 2) Başarılı sipariş (FG-01) ---")
    ok, msg, sip1 = sistem.siparis_olustur("musteri@ornek.com", [(1, 2), (2, 1)])
    print(ok, msg)
    print("Güncel stoklar:", [(u.ad, u.stok_adedi) for u in sistem.urunler.values()])

    print("\n--- 3) Yetersiz stok testi (FG-02) ---")
    ok, msg, _ = sistem.siparis_olustur("musteri@ornek.com", [(2, 5)])
    print(ok, msg)

    print("\n--- 4) Hazırlanıyor siparişi iptal ve stok iadesi (FG-04) ---")
    if sip1:
        print(sistem.siparis_iptal_et(sip1.id))
    print("İade sonrası stoklar:", [(u.ad, u.stok_adedi) for u in sistem.urunler.values()])

    print("\n--- 5) Kargodaki siparişi iptal denemesi ---")
    ok, msg, sip2 = sistem.siparis_olustur("musteri@ornek.com", [(1, 1)])
    print(ok, msg)
    if sip2:
        sip2.durum = "Kargoda"
        print(sistem.siparis_iptal_et(sip2.id))


if __name__ == "__main__":
    demo_calistir()
