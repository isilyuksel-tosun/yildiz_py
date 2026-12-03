# ROS 2 Humble Ortamında Turtlesim ile Parametrik 5 Köşeli Yıldız Çizimi (`yildiz_py`)

**Yazar:** Işıl Yüksel Tosun  
**Kurum:** Konya Teknik Üniversitesi — Yazılım Mühendisliği Bölümü  
**Konu:** ROS 2 Humble — Konum Kontrolü, Parametreler ve Servis İstemcileri  

---

## Özet

Bu çalışmada, ROS 2 Humble çerçevesi üzerinde çalışan `turtlesim` simülasyon ortamında kapalı çevrim konum kontrolü (`go_to_goal`), dinamik ROS 2 parametre yönetimi ve servis çağrısı mekanizmaları kullanılarak otonom olarak 5 köşeli yıldız çizen `yildiz_py` paketi geliştirilmiştir. Düğüm; `/turtle1/pose` konusundan aldığı anlık konum ve yönelim geri bildirimleriyle kaplumbağayı öncelikle $(3.0, 3.0)$ başlangıç koordinatına ve $0^\circ$ yönelim açısına hizalamakta, çizim öncesinde `/clear` servisini tetikleyerek sahneyi temizlemekte ve varsayılan değeri $4.0$ birim olan `kenar` parametresi doğrultusunda her köşede $144^\circ$ sola dönüş yaparak düzgün bir beş köşeli yıldız geometrisi oluşturmaktadır.

**Anahtar Kelimeler—** *ROS 2 Humble, Turtlesim, Kapalı Çevrim Kontrol, `rclpy`, ROS 2 Parametreleri, Servis İstemcisi.*

---

## I. Giriş

Mobil robotik uygulamalarında hedef noktaya yönelme, yörünge takibi ve çalışma zamanı parametrelerinin dışarıdan yapılandırılması temel yazılım gereksinimleridir. Bu ödev kapsamında geliştirilen `yildiz_py` paketi [2]; yayınlama, abone olma, parametre tanımlama ve asenkron servis çağırma kavramlarını tek bir Python düğümünde (`yildiz_cizici`) birleştirmektedir.

---

## II. Sistem Mimarisi ve Yöntem

### A. Paket Yapısı ve Bağımlılıklar
`ament_python` derleme türü ile oluşturulan `yildiz_py` paketinin bağımlılıkları ve dizin yapısı aşağıda verilmiştir:

* **Bağımlılıklar:** `rclpy`, `geometry_msgs`, `turtlesim`, `std_srvs`
* **Düğüm Adı:** `yildiz_cizici`

```text
yildiz_py/
├── images/
│   ├── turtlesim_yildiz.png
│   └── terminal_cikti.png
├── resource/
│   └── yildiz_py
├── yildiz_py/
│   ├── __init__.py
│   └── yildiz_cizici.py
├── package.xml
├── setup.cfg
├── setup.py
└── README.md
```

### B. Matematiksel Model ve Kontrol Algoritması

1. **Başlangıç Konumlandırma (`go_to_goal`):**  
   Kaplumbağanın mevcut konumu $(x, y, \theta)$ ile hedef konum $(x_d, y_d) = (3.0, 3.0)$ arasındaki Öklid mesafesi ve hedef açısı aşağıdaki bağıntılarla hesaplanır:
   $$d = \sqrt{(x_d - x)^2 + (y_d - y)^2}, \quad \theta_d = \operatorname{atan2}(y_d - y,\ x_d - x)$$
   Açısal hata $e_\theta = \operatorname{normalize}(\theta_d - \theta)$ oransal kontrolcü ($K_\omega$) ile sıfırlanırken doğrusal hız $v = \min(K_v \cdot d,\ v_{\max})$ ile hedefe yaklaşılır. Hedefe ulaşıldığında yönelim açısı $\theta = 0\text{ rad}$ ($0^\circ$) olacak şekilde hizalanır.

2. **Sahne Temizleme (Bonus `/clear` Servisi):**  
   Başlangıç konumuna ilerlerken oluşan izi silmek amacıyla çizime başlamadan önce `std_srvs/srv/Empty` tipindeki `/clear` servisi asenkron olarak çağrılır.

3. **5 Köşeli Yıldız Geometrisi ve `kenar` Parametresi:**  
   Dış köşe dönüş açısı $\Delta\theta = 144^\circ = \frac{4\pi}{5}\text{ rad}$ olarak belirlenmiştir. Düğüm, `kenar` parametresinden aldığı uzunluk kadar doğrusal ilerleyip $144^\circ$ sola dönme döngüsünü $5$ kez tekrarlayarak kapalı 5 köşeli yıldızı tamamlar ($5 \times 144^\circ = 720^\circ = 2 \times 360^\circ$).

---

## III. Kurulum ve Çalıştırma Komutları

### A. Paketin Derlenmesi
```bash
cd ~/ros2_ws
colcon build --packages-select yildiz_py
source install/setup.bash
```

### B. Düğümlerin Çalıştırılması
1. **Turtlesim Simülatörünü Başlatma (1. Terminal):**
   ```bash
   ros2 run turtlesim turtlesim_node
   ```

2. **Varsayılan Parametre (`kenar = 4.0`) ile Yıldız Çizdirme (2. Terminal):**
   ```bash
   source ~/ros2_ws/install/setup.bash
   ros2 run yildiz_py yildiz_cizici
   ```

3. **Özel Kenar Uzunluğu Parametresi ile Çalıştırma (İsteğe Bağlı):**
   ```bash
   ros2 run yildiz_py yildiz_cizici --ros-args -p kenar:=2.5
   ```

---

## IV. Deneysel Sonuçlar ve Ekran Görüntüleri

Geliştirilen düğüm ROS 2 Humble üzerinde çalıştırılarak hem simülasyon ortamındaki geometrik çıktı hem de terminal üzerindeki düğüm günlükleri doğrulanmıştır.

### Şekil 1: Turtlesim Ortamında Çizilen 5 Köşeli Yıldız Çıktısı

![Turtlesim Yıldız Çıktısı](images/turtlesim_yildiz.png)

**Şekil 1 Açıklaması:** Simülasyon başlatıldıktan sonra kaplumbağa varsayılan orta noktadan $(3.0, 3.0)$ başlangıç koordinatına hareket etmiş ve yönelim açısını $0^\circ$ olarak ayarlamıştır. Çizime başlamadan önce `/clear` servisi tetiklendiği için başlangıç noktasına giderken oluşan çizgi silinmiş, yalnızca saf yıldız geometrisi ekranda kalmıştır. Ardından varsayılan `kenar = 4.0` parametresi ile $5$ kez $4.0$ birim ileri gidilip her köşede $144^\circ$ sola dönülerek başlangıç ve bitiş noktası tam örtüşen kapalı 5 köşeli yıldız elde edilmiştir.

---

### Şekil 2: Düğüm Çalışma Logları ve Komut Satırı Çıktısı

![Terminal Çıktısı](images/terminal_cikti.png)

**Şekil 2 Açıklaması:** `yildiz_cizici` düğümünün çalışma zamanı günlükleri (logları) görülmektedir. Düğümün `kenar=4.0` parametresiyle başlatıldığı, kapalı çevrim `go_to_goal` kontrolcüsü ile hedef noktaya $x=3.01,\ y=3.01$ ve $\theta=-0.03^\circ$ hassasiyetiyle ulaştığı, bonus gereksinimi olan `/clear` servisini başarıyla çağırarak ekranı temizlediği ve `Kenar 1/5` adımından `Kenar 5/5` adımına kadar tüm kenarları sırayla tamamlayarak çizimi sonlandırdığı doğrulanmaktadır.

---

## V. Sonuç

Geliştirilen `yildiz_py` paketi ile ödev kapsamında istenen tüm işlevsel gereksinimler (paket bağımlılıkları, `go_to_goal` ile $(3.0, 3.0)$ konumuna ve $0^\circ$ açısına hizalama, `kenar` parametresi, 5 köşeli yıldız çizimi ve bonus `/clear` servis çağrısı) başarıyla gerçekleştirilmiştir [2].

---

## Kaynaklar

[1] Open Robotics, "ROS 2 Humble Hawksbill Documentation: Beginner Client Libraries," 2022. [Çevrimiçi]. Erişim: https://docs.ros.org/en/humble/Tutorials/Beginner-Client-Libraries.html  
[2] Konya Teknik Üniversitesi, *ROS 2 Humble Uygulama Ödevi: Kaplumbağayla Yıldız Çizme (`yildiz_py`)*, 2026.
