import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QTabWidget, QLabel, QLineEdit, 
                             QPushButton, QTableWidget, QTableWidgetItem, 
                             QMessageBox, QDoubleSpinBox, QFormLayout, QHeaderView, QComboBox, QTextEdit, QFrame)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QFont, QIcon

# =================================================================
# 1. SINIF TANIMLAMALARI (Business Logic)
# =================================================================

class Musteri:
    def __init__(self, musteri_id, ad, telefon):
        self.musteri_id = musteri_id
        self.ad = ad
        self.telefon = telefon
        self.satislar = []
        self.destek_talepleri = []

class Satis:
    def __init__(self, satis_id, urun, fiyat):
        self.satis_id = satis_id
        self.urun = urun
        self.fiyat = fiyat

class DestekTalebi:
    def __init__(self, talep_id, aciklama):
        self.talep_id = talep_id
        self.aciklama = aciklama
        self.durum = "Açık"

# =================================================================
# 2. ARAYÜZ VE YÖNETİM SİSTEMİ
# =================================================================

class CRM_Sistemi(QMainWindow):
    def __init__(self):
        super().__init__()
        self.musteriler = {}
        
        self.setWindowTitle("Nizamiyet CRM v2.0 - Professional Edition")
        self.resize(1100, 800)
        
        # MODERN DARK THEME CSS
        self.setStyleSheet("""
            QMainWindow { background-color: #1e272e; }
            
            /* Tab Menü Tasarımı */
            QTabWidget::pane { border: 1px solid #3d4e5e; background: #2f3542; border-radius: 5px; }
            QTabBar::tab { 
                background: #2f3542; color: #a4b0be; padding: 15px 30px; 
                font-size: 14px; border-top-left-radius: 8px; border-top-right-radius: 8px;
                margin-right: 2px;
            }
            QTabBar::tab:selected { background: #575fcf; color: white; font-weight: bold; }
            QTabBar::tab:hover { background: #3d4e5e; }

            /* Giriş Alanları */
            QLineEdit, QDoubleSpinBox, QComboBox, QTextEdit {
                background-color: #57606f; border: 1px solid #2f3542;
                border-radius: 6px; padding: 8px; color: white; font-size: 13px;
            }
            QLineEdit:focus { border: 1px solid #70a1ff; background-color: #2f3542; }

            /* Buton Tasarımları */
            QPushButton { 
                background-color: #05c46b; color: white; border-radius: 6px; 
                padding: 12px; font-weight: bold; font-size: 13px; min-width: 100px;
            }
            QPushButton:hover { background-color: #2ecc71; }
            QPushButton:pressed { background-color: #27ae60; }
            
            /* Tablo Tasarımı */
            QTableWidget { 
                background-color: #2f3542; color: white; gridline-color: #57606f; 
                border-radius: 8px; font-size: 13px;
            }
            QHeaderView::section { 
                background-color: #575fcf; color: white; padding: 8px; 
                border: none; font-weight: bold;
            }
            QTableWidget::item:selected { background-color: #70a1ff; }

            QLabel { color: #f1f2f6; font-size: 14px; }
            h3 { color: #70a1ff; font-weight: bold; margin-bottom: 10px; }
        """)

        self.merkez = QWidget()
        self.setCentralWidget(self.merkez)
        self.main_layout = QVBoxLayout(self.merkez)
        self.main_layout.setContentsMargins(20, 20, 20, 20)

        # Başlık Alanı
        self.header = QLabel("NIZAMIYET CRM")
        self.header.setFont(QFont("Arial", 20, QFont.Bold))
        self.header.setAlignment(Qt.AlignCenter)
        self.header.setStyleSheet("color: #70a1ff; margin-bottom: 10px;")
        self.main_layout.addWidget(self.header)

        self.sekmeler = QTabWidget()
        self.main_layout.addWidget(self.sekmeler)

        self.arayuz_hazirla()
        self.ornek_veri_yukle()
        self.guncelle()

    def arayuz_hazirla(self):
        # --- SEKME 1: MÜŞTERİ YÖNETİMİ ---
        self.tab_musteri = QWidget()
        m_layout = QVBoxLayout(self.tab_musteri)
        
        self.tablo_musteriler = QTableWidget(0, 3)
        self.tablo_musteriler.setHorizontalHeaderLabels(["Müşteri ID", "Ad Soyad", "Telefon"])
        self.tablo_musteriler.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tablo_musteriler.setSelectionBehavior(QTableWidget.SelectRows)
        self.tablo_musteriler.setAlternatingRowColors(True)
        
        form_frame = QFrame()
        form_frame.setStyleSheet("background-color: #3d4e5e; border-radius: 10px; padding: 10px;")
        form_m = QFormLayout(form_frame)
        
        self.in_m_id = QLineEdit(); self.in_m_ad = QLineEdit(); self.in_m_tel = QLineEdit()
        self.in_m_tel.setPlaceholderText("05XX XXX XX XX")
        
        form_m.addRow("Müşteri ID:", self.in_m_id)
        form_m.addRow("Ad Soyad:", self.in_m_ad)
        form_m.addRow("Telefon:", self.in_m_tel)
        
        btn_m_ekle = QPushButton("＋ Müşteri Kaydet")
        btn_m_ekle.clicked.connect(self.musteri_ekle_islem)
        
        m_layout.addWidget(QLabel("<h3>👥 Müşteri Portföy Yönetimi</h3>"))
        m_layout.addWidget(self.tablo_musteriler)
        m_layout.addWidget(form_frame)
        m_layout.addWidget(btn_m_ekle)
        self.sekmeler.addTab(self.tab_musteri, "Müşteriler")

        # --- SEKME 2: SATIŞ YÖNETİMİ ---
        self.tab_satis = QWidget()
        s_layout = QVBoxLayout(self.tab_satis)
        s_container = QFrame()
        s_container.setFixedWidth(500)
        s_container.setStyleSheet("background-color: #3d4e5e; border-radius: 15px;")
        
        s_inner_layout = QFormLayout(s_container)
        s_inner_layout.setContentsMargins(30, 30, 30, 30)
        s_inner_layout.setSpacing(15)

        self.combo_s_musteri = QComboBox()
        self.in_s_urun = QLineEdit()
        self.in_s_fiyat = QDoubleSpinBox()
        self.in_s_fiyat.setRange(0, 1000000); self.in_s_fiyat.setSuffix(" ₺")
        
        s_inner_layout.addRow(QLabel("<h3>💰 Yeni Satış</h3>"))
        s_inner_layout.addRow("Müşteri Seçin:", self.combo_s_musteri)
        s_inner_layout.addRow("Satılan Ürün:", self.in_s_urun)
        s_inner_layout.addRow("Satış Fiyatı:", self.in_s_fiyat)
        
        btn_s_kaydet = QPushButton("Satışı Tamamla")
        btn_s_kaydet.setStyleSheet("background-color: #ffa801;")
        btn_s_kaydet.clicked.connect(self.satis_ekle_islem)
        s_inner_layout.addRow(btn_s_kaydet)
        
        s_layout.addStretch()
        s_layout.addWidget(s_container, alignment=Qt.AlignCenter)
        s_layout.addStretch()
        self.sekmeler.addTab(self.tab_satis, "Satış Yap")

        # --- SEKME 3: DESTEK TALEPLERİ ---
        self.tab_destek = QWidget()
        d_layout = QVBoxLayout(self.tab_destek)
        
        d_container = QFrame()
        d_container.setStyleSheet("background-color: #3d4e5e; border-radius: 15px;")
        d_inner_layout = QFormLayout(d_container)
        d_inner_layout.setContentsMargins(30, 30, 30, 30)
        
        self.combo_d_musteri = QComboBox()
        self.in_d_aciklama = QTextEdit()
        
        d_inner_layout.addRow(QLabel("<h3>🛠️ Destek Bileti</h3>"))
        d_inner_layout.addRow("Müşteri:", self.combo_d_musteri)
        d_inner_layout.addRow("Konu/Açıklama:", self.in_d_aciklama)
        
        btn_d_kaydet = QPushButton("Bileti Gönder")
        btn_d_kaydet.setStyleSheet("background-color: #575fcf;")
        btn_d_kaydet.clicked.connect(self.destek_ekle_islem)
        d_inner_layout.addRow(btn_d_kaydet)
        
        d_layout.addWidget(d_container)
        self.sekmeler.addTab(self.tab_destek, "Destek Masası")

    # =================================================================
    # 3. YÖNETİMSEL METODLAR
    # =================================================================

    def musteri_ekle_islem(self):
        m_id = self.in_m_id.text().strip()
        m_ad = self.in_m_ad.text().strip()
        m_tel = self.in_m_tel.text().strip()
        
        if m_id and m_ad:
            self.musteriler[m_id] = Musteri(m_id, m_ad, m_tel)
            self.guncelle()
            QMessageBox.information(self, "Sistem Mesajı", f"<b>{m_ad}</b> başarıyla portföye eklendi.")
            self.in_m_id.clear(); self.in_m_ad.clear(); self.in_m_tel.clear()
        else:
            QMessageBox.warning(self, "Hata", "Müşteri ID ve Ad alanları boş bırakılamaz!")

    def satis_ekle_islem(self):
        m_id = self.combo_s_musteri.currentData()
        urun_ad = self.in_s_urun.text().strip()
        if m_id and urun_ad:
            s_id = len(self.musteriler[m_id].satislar) + 1
            yeni_satis = Satis(s_id, urun_ad, self.in_s_fiyat.value())
            self.musteriler[m_id].satislar.append(yeni_satis)
            QMessageBox.information(self, "Başarılı", f"Satış işlemi onaylandı.\nMüşteri: {self.musteriler[m_id].ad}")
            self.in_s_urun.clear()

    def destek_ekle_islem(self):
        m_id = self.combo_d_musteri.currentData()
        aciklama = self.in_d_aciklama.toPlainText().strip()
        if m_id and aciklama:
            t_id = len(self.musteriler[m_id].destek_talepleri) + 100
            yeni_talep = DestekTalebi(t_id, aciklama)
            self.musteriler[m_id].destek_talepleri.append(yeni_talep)
            QMessageBox.information(self, "Bilgi", "Destek bileti oluşturuldu. Teknik ekibe iletildi.")
            self.in_d_aciklama.clear()

    def guncelle(self):
        self.tablo_musteriler.setRowCount(0)
        self.combo_s_musteri.clear()
        self.combo_d_musteri.clear()
        
        for m_id, m in self.musteriler.items():
            row = self.tablo_musteriler.rowCount()
            self.tablo_musteriler.insertRow(row)
            self.tablo_musteriler.setItem(row, 0, QTableWidgetItem(m_id))
            self.tablo_musteriler.setItem(row, 1, QTableWidgetItem(m.ad))
            self.tablo_musteriler.setItem(row, 2, QTableWidgetItem(m.telefon))
            
            self.combo_s_musteri.addItem(m.ad, m_id)
            self.combo_d_musteri.addItem(m.ad, m_id)

    def ornek_veri_yukle(self):
        self.musteriler["1"] = Musteri("1", "Umut Yılmaz", "0555-111-2233")
        self.musteriler["2"] = Musteri("2", "Fırat Parlak", "0544-333-4455")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    # Uygulama genelinde font ayarı
    app.setFont(QFont("Segoe UI", 10))
    pencere = CRM_Sistemi()
    pencere.show()
    sys.exit(app.exec_())