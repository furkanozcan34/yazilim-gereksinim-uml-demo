# Yazılım Gereksinim Analizi ve UML Diyagramı Üreticisi

**Örnek Sistem:** Butik Sipariş ve Stok Yönetimi Sistemi

---

## Teslim Özeti

Bu depo; ham ve eksik bir yazılım gereksinim metnindeki belirsizliklerin, çelişkilerin ve eksik akışların tespit edilmesini, gereksinimlerin test edilebilir maddeler halinde yeniden düzenlenmesini ve sistemin UML diyagramlarıyla modellenmesini içerir. Çalışmada sipariş oluşturma (stok doğrulama, ödeme kontrolü, stok düşme) ve sipariş iptali (durum kontrolü, iptal kaydı, stok iadesi) akışları önceliklendirilmiştir.

---

## 1. Giriş ve Sistem Kapsamı

Bu çalışma; ham veya eksik bir yazılım senaryosundaki belirsizlikleri, çelişkileri ve eksik iş akışlarını tespit etmeyi, gereksinimleri net ve ölçülebilir maddeler halinde yeniden düzenlemeyi ve sistem mimarisini UML diyagramlarıyla modellemeyi amaçlar.

* **Kapsam:** Ürün listeleme ve arama, sepet ve sipariş oluşturma, ödeme doğrulama, stok düşme/iade, sipariş iptali ve yönetici tarafından ürün/fiyat/stok yönetimi.
* **Temel Aktörler:** Müşteri, Yönetici, Ödeme Servisi (dış servis).

---

## 2. Hata ve Eksiklik Analizi

Ham senaryoda yapılan incelemede şu temel sorunlar tespit edilmiştir:

1. **Belirsiz ve Ölçülemez İfadeler:** *"Sipariş hızlıca oluşturulur"* gibi ifadeler net süre veya kabul kriteri içermemektedir.
2. **Eksik Hata ve Alternatif Akışlar:** Sepete ürün eklendikten sonra ödeme aşamasında stok yetersiz kalırsa, ödeme reddedilirse veya form alanları eksik girilirse sistemin nasıl davranacağı tanımlanmamıştır.
3. **Çelişkiye Açık Kurallar:** Stoksuz satışın engellenmesi ile kampanya/sepet anındaki durumların birbirine bağlanmaması, çakışan siparişlerde stok tutarsızlığına yol açabilecek açıklık barındırmaktadır.
4. **İş Kurallarının Eksikliği:** Sipariş iptalinin hangi aşamaya kadar yapılabileceği, iptal sonrası stoğun geri alınıp alınmayacağı ve ürün fiyat güncellemesinde alt sınır (`0`'dan büyük olma) kuralı açık değildir.
5. **Fonksiyonel ve Fonksiyonel Olmayan Ayrımı:** İşlevsel adımlar ile performans/güvenlik beklentileri net ayrıştırılmamıştır.

---

## 3. Yeniden Düzenlenmiş Gereksinimler

### 3.1. Fonksiyonel Gereksinimler

* **FG-01 (Stok Kontrolü ve Sipariş Oluşturma):** Sistem, sipariş onaylanmadan önce sepetteki her ürün için güncel stoğu kontrol eder; stok yeterliyse siparişi oluşturur, ödemeyi alır ve stoğu sipariş adedi kadar düşer.
* **FG-02 (Yetersiz Stok Akışı):** Sipariş anında herhangi bir ürünün stoğu yetersizse sipariş oluşturulmaz; hangi ürünün stoğunun yetersiz olduğu kullanıcıya bildirilir.
* **FG-03 (Fiyat Güncelleme Kuralı):** Yönetici, ürün fiyatını yalnızca `0`'dan büyük bir değer olarak güncelleyebilir; güncellenen fiyat yeni oluşturulacak/onaylanacak siparişlere uygulanır.
* **FG-04 (Sipariş İptali ve Stok İadesi):** Müşteri, durumu *"Hazırlanıyor"* olan siparişi kargoya verilmeden önce iptal edebilir; iptal onaylandığında ilgili ürünlerin stok adetleri sisteme geri eklenir.

### 3.2. Fonksiyonel Olmayan Gereksinimler

* **NFG-01 (Performans ve Güvenlik):** Ürün arama ve listeleme işlemleri normal yük altında `2` saniyenin altında yanıt verir; kullanıcı kimlik ve şifre bilgileri güvenli biçimde korunur.

---

## 4. UML Diyagramları

> **Not:** GitHub üzerinde `mermaid` kod blokları doğrudan şema olarak render edilir. İstenirse kodlar [Mermaid Live Editor](https://mermaid.live) üzerinden PNG/SVG olarak dışa aktarılıp repoya görsel olarak da eklenebilir.

### 4.1. Use Case (Kullanım Durumu) Diyagramı

Müşteri, Yönetici ve Ödeme Servisi aktörlerinin sistemdeki temel işlevlerle ilişkisini gösterir.

```mermaid
flowchart LR
    M["Müşteri"]
    Y["Yönetici"]
    O["Ödeme Servisi"]

    subgraph Sistem["Butik Sipariş ve Stok Sistemi"]
        UC1["Ürünleri Listele / Ara"]
        UC2["Sepete Ekle"]
        UC3["Sipariş Oluştur"]
        UC4["Sipariş İptal Et"]
        UC5["Ürün Ekle / Fiyat Güncelle"]
        UC6["Stok Durumunu Görüntüle"]
    end

    M --> UC1
    M --> UC2
    M --> UC3
    M --> UC4
    UC3 -.->|"<<include>>"| UC6
    UC3 --> O

    Y --> UC5
    Y --> UC6
    UC5 -.->|"<<include>>"| UC6
