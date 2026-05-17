import sys
import csv   
import shutil
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QPushButton, QLineEdit, QFrame, QGridLayout, QScrollArea,
    QCalendarWidget, QMessageBox, QTableWidget, QTableWidgetItem, 
    QHeaderView, QStackedWidget, QDialog, QFormLayout, QDialogButtonBox, 
    QComboBox, QDateTimeEdit, QFileDialog
)
from PyQt5.QtCore import Qt, pyqtSignal, QSize, QRectF, QDateTime
from PyQt5.QtGui import QFont, QIcon, QColor, QPainter, QPen, QPainterPath

from doktor_randevu_sistemi import initialize_system

# =====================================================================
# GLOBAL STYLESHEET
# =====================================================================
STYLESHEET = """
/* Master Style Sheet */
QMainWindow, QStackedWidget {
    background-color: #020617;
}

/* Sidebar */
QFrame#sidebar {
    background-color: #0f172a;
    border-right: 1px solid rgba(255, 255, 255, 0.05);
}

QPushButton#menuItem {
    background-color: transparent;
    color: #9ca3af;
    text-align: left;
    padding: 12px 20px;
    font-size: 14px;
    border: none;
    border-radius: 8px;
}

QPushButton#menuItem:hover {
    background-color: rgba(255, 255, 255, 0.05);
    color: #e5e7eb;
}

QPushButton#menuItem:checked {
    background-color: rgba(16, 185, 129, 0.15);
    color: #10b981;
    font-weight: bold;
}

/* Off-White Text */
QLabel { color: #f8fafc; }
QLabel#appTitle { font-size: 20px; font-weight: bold; color: #10b981; }
QLabel#pageTitle { font-size: 26px; font-weight: bold; margin-bottom: 20px; }

QFrame#card {
    background-color: #111827;
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 15px;
}
QLabel#cardTitle { color: #cbd5e1; font-size: 13px; }
QLabel#cardNumber { color: #f8fafc; font-size: 32px; font-weight: bold; }

QLineEdit, QComboBox, QDateTimeEdit {
    background-color: #111827;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 8px;
    padding: 8px 15px;
    color: #f8fafc;
    font-size: 13px;
}
QLineEdit:focus, QComboBox:focus, QDateTimeEdit:focus { border: 1px solid #10b981; }

QComboBox::drop-down {
    border: none;
}
QComboBox QAbstractItemView {
    background-color: #111827;
    color: #e5e7eb;
    selection-background-color: rgba(16, 185, 129, 0.2);
}

/* Dialogs */
QDialog {
    background-color: #0f172a;
}

/* Action Buttons */
QPushButton#actionBtn {
    background-color: #10b981;
    color: white;
    font-weight: bold;
    border: none;
    border-radius: 8px;
    padding: 10px;
}
QPushButton#actionBtn:hover {
    background-color: #059669;
}

/* Tables */
QTableWidget {
    background-color: #111827;
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 10px;
    color: #e5e7eb;
    gridline-color: rgba(255, 255, 255, 0.05);
    selection-background-color: rgba(16, 185, 129, 0.2);
    selection-color: #10b981;
}
QHeaderView::section {
    background-color: #0f172a;
    color: #9ca3af;
    padding: 8px;
    border: none;
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    font-weight: bold;
}

/* Scrollbars */
QScrollBar:vertical { border: none; background: #020617; width: 8px; border-radius: 4px; }
QScrollBar::handle:vertical { background: #0f172a; min-height: 20px; border-radius: 4px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { border: none; background: none; }

/* Calendar Widget Customization */
QCalendarWidget QWidget#qt_calendar_navigationbar { background-color: #111827; }
QCalendarWidget QToolButton {
    color: #e5e7eb; font-size: 14px; font-weight: bold; background-color: transparent; border: none;
}
QCalendarWidget QToolButton:hover { background-color: rgba(255,255,255,0.05); border-radius: 4px; }
QCalendarWidget QMenu { background-color: #0f172a; color: white; border: 1px solid #10b981; }
QCalendarWidget QSpinBox { background-color: #0f172a; color: white; border: 1px solid #10b981; }
QCalendarWidget QAbstractItemView:enabled {
    background-color: #0f172a; color: #e5e7eb; selection-background-color: #10b981;
    selection-color: white; border-radius: 8px; outline: none;
}
QCalendarWidget QAbstractItemView:disabled { color: #475569; }
QCalendarWidget QTableView {
    alternate-background-color: #111827; border: none;
}
"""

# =====================================================================
# WIDGETS
# =====================================================================
class Sidebar(QFrame):
    page_changed = pyqtSignal(int)

    def __init__(self):
        super().__init__()
        self.setObjectName("sidebar")
        self.setFixedWidth(220)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(15, 30, 15, 20)
        self.layout.setSpacing(10)
        self.setup_ui()

    def setup_ui(self):
        title = QLabel("DOKTOR\nRANDEVU")
        title.setObjectName("appTitle")
        title.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(title)
        self.layout.addSpacing(30)

        self.buttons = []
        menu_items = [

            ("Gösterge Paneli", 0), ("Randevular", 1), ("Hastalar", 2),
            ("Doktorlar", 3), ("Mesajlar", 4), ("Raporlar", 5)
        ]

        for text, index in menu_items:
            btn = QPushButton(f"  {text}")
            btn.setObjectName("menuItem")
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, idx=index: self.on_menu_click(idx))
            self.buttons.append(btn)
            self.layout.addWidget(btn)

        self.layout.addStretch()
        if self.buttons:
            self.buttons[0].setChecked(True)

    def on_menu_click(self, index):
        for i, btn in enumerate(self.buttons):
            btn.setChecked(i == index)
        self.page_changed.emit(index)

class CardWidget(QFrame):
    def __init__(self, title: str, value: str, trend: str = "", color: str = "#10b981"):
        super().__init__()
        self.setObjectName("card")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        top_layout = QHBoxLayout()
        icon_lbl = QLabel("●")
        icon_lbl.setStyleSheet(f"color: {color}; font-size: 16px;")
        title_lbl = QLabel(title)
        title_lbl.setObjectName("cardTitle")
        top_layout.addWidget(icon_lbl)
        top_layout.addWidget(title_lbl)
        top_layout.addStretch()

        self.num_lbl = QLabel(value)
        self.num_lbl.setObjectName("cardNumber")

        self.trend_lbl = QLabel(trend)
        self.trend_lbl.setStyleSheet(f"color: {'#ef4444' if '-' in trend else '#10b981'}; font-size: 12px;")

        layout.addLayout(top_layout)
        layout.addWidget(self.num_lbl)
        layout.addWidget(self.trend_lbl)

    def update_value(self, value: str, trend: str = ""):
        self.num_lbl.setText(value)
        if trend:
            self.trend_lbl.setText(trend)

class TableWidget(QTableWidget):
    def __init__(self, columns: list):
        super().__init__()
        self.setColumnCount(len(columns))
        self.setHorizontalHeaderLabels(columns)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.verticalHeader().setVisible(False)
        self.verticalHeader().setDefaultSectionSize(40)
        self.setEditTriggers(QTableWidget.NoEditTriggers)
        self.setSelectionBehavior(QTableWidget.SelectRows)
        self.setShowGrid(False)

    def set_data(self, data: list):
        self.clearContents()
        self.setRowCount(len(data))
        for row_idx, row_data in enumerate(data):
            for col_idx, col_data in enumerate(row_data):
                if isinstance(col_data, QWidget):
                    self.setCellWidget(row_idx, col_idx, col_data)
                else:
                    item = QTableWidgetItem(str(col_data))
                    item.setTextAlignment(Qt.AlignCenter)
                    self.setItem(row_idx, col_idx, item)

class CircularProgressWidget(QWidget):
    def __init__(self, value: int, color: str, title: str):
        super().__init__()
        self.value = value
        self.color = color
        self.title = title
        self.setMinimumSize(120, 140)

    def set_value(self, value):
        self.value = value
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(10, 10, 100, 100)
        
        pen_bg = QPen(QColor("#0f172a"))
        pen_bg.setWidth(10)
        pen_bg.setCapStyle(Qt.RoundCap)
        painter.setPen(pen_bg)
        painter.drawArc(rect, 0, 360 * 16)

        pen_val = QPen(QColor(self.color))
        pen_val.setWidth(10)
        pen_val.setCapStyle(Qt.RoundCap)
        painter.setPen(pen_val)
        span_angle = int((self.value / 100) * 360 * 16)
        painter.drawArc(rect, 90 * 16, -span_angle)

        painter.setPen(QColor("#e5e7eb"))
        painter.setFont(QFont("Arial", 14, QFont.Bold))
        painter.drawText(rect, Qt.AlignCenter, f"{self.value}%")

        painter.setPen(QColor("#9ca3af"))
        painter.setFont(QFont("Arial", 10))
        painter.drawText(QRectF(0, 115, 120, 20), Qt.AlignCenter, self.title)

# =====================================================================
# DIALOGS
# =====================================================================
class AddPatientDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Hasta Ekle")
        self.setMinimumWidth(300)
        self.layout = QFormLayout(self)
        
        self.tc_input = QLineEdit()
        self.f_name_input = QLineEdit()
        self.l_name_input = QLineEdit()
        self.phone_input = QLineEdit()
        
        self.layout.addRow(QLabel("TC Kimlik:"), self.tc_input)
        self.layout.addRow(QLabel("Ad:"), self.f_name_input)
        self.layout.addRow(QLabel("Soyad:"), self.l_name_input)
        self.layout.addRow(QLabel("Telefon:"), self.phone_input)
        
        self.buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        self.layout.addWidget(self.buttons)

    def get_data(self):
        return self.tc_input.text().strip(), self.f_name_input.text().strip(), self.l_name_input.text().strip(), self.phone_input.text().strip()

class AddDoctorDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Doktor Ekle")
        self.setMinimumWidth(300)
        self.layout = QFormLayout(self)
        
        self.f_name_input = QLineEdit()
        self.l_name_input = QLineEdit()
        self.spec_input = QLineEdit()
        self.from_input = QDateTimeEdit(QDateTime.currentDateTime())
        self.to_input = QDateTimeEdit(QDateTime.currentDateTime())
        
        self.layout.addRow(QLabel("Ad:"), self.f_name_input)
        self.layout.addRow(QLabel("Soyad:"), self.l_name_input)
        self.layout.addRow(QLabel("Uzmanlık:"), self.spec_input)
        self.layout.addRow(QLabel("Başlangıç:"), self.from_input)
        self.layout.addRow(QLabel("Bitiş:"), self.to_input)
        
        self.buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        self.layout.addWidget(self.buttons)

    def get_data(self):
        return self.f_name_input.text().strip(), self.l_name_input.text().strip(), \
               self.spec_input.text().strip(), self.from_input.text(), self.to_input.text()

class AddAppointmentDialog(QDialog):
    def __init__(self, patients, doctors, parent=None):
        super().__init__(parent)
        self.doctors = doctors
        self.setWindowTitle("Randevu Ekle")
        self.setMinimumWidth(350)
        self.layout = QFormLayout(self)
        
        self.patient_combo = QComboBox()
        for p in patients:
            self.patient_combo.addItem(p.get_display_info(), p.get_id())
            
        self.spec_combo = QComboBox()
        specs = sorted(list(set(d.get_specialization() for d in doctors)))
        self.spec_combo.addItems(specs)
        self.spec_combo.currentIndexChanged.connect(self.update_doctors)
            
        self.doctor_combo = QComboBox()
        self.update_doctors()
            
        self.datetime_edit = QDateTimeEdit(QDateTime.currentDateTime())
        self.datetime_edit.setDisplayFormat("yyyy-MM-dd HH:mm")
        
        self.layout.addRow(QLabel("Hasta:"), self.patient_combo)
        self.layout.addRow(QLabel("Uzmanlık:"), self.spec_combo)
        self.layout.addRow(QLabel("Doktor:"), self.doctor_combo)
        self.layout.addRow(QLabel("Tarih ve Saat:"), self.datetime_edit)
        
        self.buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        self.layout.addWidget(self.buttons)

    def update_doctors(self):
        self.doctor_combo.clear()
        selected_spec = self.spec_combo.currentText()
        for d in self.doctors:
            if d.get_specialization() == selected_spec:
                self.doctor_combo.addItem(d.get_full_name(), d.get_id())

    def get_data(self):
        return self.patient_combo.currentData(), self.doctor_combo.currentData(), self.datetime_edit.dateTime().toString("yyyy-MM-dd HH:mm")

# =====================================================================
# PAGES
# =====================================================================
class DashboardPage(QWidget):
    def __init__(self, services):
        super().__init__()
        self.services = services
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(30, 30, 30, 30)
        self.layout.setSpacing(25)
        self.setup_ui()

    def setup_ui(self):
        # --- Header ---
        header_layout = QHBoxLayout()
        title = QLabel("Gösterge Paneli Özeti")
        title.setObjectName("pageTitle")
        date_lbl = QLabel(QDateTime.currentDateTime().toString("dddd, MMMM d, yyyy"))
        date_lbl.setStyleSheet("color: #9ca3af; font-size: 14px; font-weight: bold;")
        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(date_lbl)
        self.layout.addLayout(header_layout)

        # --- Main Split Layout ---
        main_split = QHBoxLayout()
        main_split.setSpacing(20)
        self.layout.addLayout(main_split)

        # === LEFT COLUMN ===
        left_col = QVBoxLayout()
        left_col.setSpacing(20)
        main_split.addLayout(left_col, 5) # 5 parts wide

        self.cards_layout = QHBoxLayout()
        self.cards_layout.setSpacing(15)
        self.card_apps = CardWidget("Bugünkü Randevular", "0", "Yükleniyor...", "#10b981")
        self.card_patients = CardWidget("Toplam Hasta", "0", "Aktif", "#8b5cf6")
        self.card_doctors = CardWidget("Toplam Doktor", "0", "Aktif", "#3b82f6")
        self.cards_layout.addWidget(self.card_apps)
        self.cards_layout.addWidget(self.card_patients)
        self.cards_layout.addWidget(self.card_doctors)
        left_col.addLayout(self.cards_layout)

        # Today's Schedule Panel
        apps_panel = QFrame()
        apps_panel.setObjectName("card")
        apps_layout = QVBoxLayout(apps_panel)
        apps_title = QLabel("Bugünün Programı")
        apps_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #e5e7eb; margin-bottom: 10px;")
        apps_layout.addWidget(apps_title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        self.apps_container = QWidget()
        self.today_apps_layout = QVBoxLayout(self.apps_container)
        self.today_apps_layout.setContentsMargins(0, 0, 0, 0)
        self.today_apps_layout.setSpacing(10)
        self.today_apps_layout.addStretch()
        scroll.setWidget(self.apps_container)
        apps_layout.addWidget(scroll)
        left_col.addWidget(apps_panel)

        # === RIGHT COLUMN ===
        right_col = QVBoxLayout()
        right_col.setSpacing(20)
        main_split.addLayout(right_col, 2) # 2 parts wide

        center_panel = QFrame()
        center_panel.setObjectName("card")
        center_layout = QVBoxLayout(center_panel)
        self.calendar = QCalendarWidget()
        self.calendar.setGridVisible(True)
        center_layout.addWidget(self.calendar)
        right_col.addWidget(center_panel)

        right_panel = QFrame()
        right_panel.setObjectName("card")
        right_layout = QVBoxLayout(right_panel)
        occ_title = QLabel("Klinik Doluluğu")
        occ_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #e5e7eb;")
        occ_title.setAlignment(Qt.AlignCenter)
        right_layout.addWidget(occ_title)
        
        self.chart = CircularProgressWidget(0, "#10b981", "Dolu")
        right_layout.addWidget(self.chart, alignment=Qt.AlignCenter)
        right_col.addWidget(right_panel)

    def refresh_data(self):
        today_apps = self.services['appointment'].get_today_appointments()
        patients = self.services['patient'].get_all_patients()
        doctors = self.services['doctor'].get_all_doctors()
        occupancy = self.services['appointment'].calculate_occupancy()

        pat_dict = {p.get_id(): p.get_full_name() for p in patients}
        doc_dict = {d.get_id(): d.get_full_name() for d in doctors}
        pending_count = sum(1 for a in today_apps if a.get_status() == "PLANLANDI")

        self.card_apps.update_value(str(len(today_apps)), f"{pending_count} Bekliyor")
        self.card_patients.update_value(str(len(patients)), "Aktif")
        self.card_doctors.update_value(str(len(doctors)), "Aktif")
        self.chart.set_value(int(occupancy))

        while self.today_apps_layout.count() > 1:
            child = self.today_apps_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        if not today_apps:
            lbl = QLabel("Bugün için planlanmış randevu yok.")
            lbl.setStyleSheet("color: #475569; font-style: italic; font-size: 14px; padding: 20px;")
            lbl.setAlignment(Qt.AlignCenter)
            self.today_apps_layout.insertWidget(0, lbl)
        else:
            for i, app in enumerate(today_apps):
                p_name = pat_dict.get(app.get_patient_id(), "Bilinmeyen Hasta")
                d_name = doc_dict.get(app.get_doctor_id(), "Bilinmeyen Doktor")
                time_str = app.get_datetime().split(" ")[1] if " " in app.get_datetime() else app.get_datetime()
                status = app.get_status()
                color = "#10b981" if status == "PLANLANDI" else "#ef4444"

                app_frame = QFrame()
                app_frame.setStyleSheet(f"background-color: #0f172a; border-left: 4px solid {color}; border-radius: 6px;")
                app_layout = QHBoxLayout(app_frame)
                app_layout.setContentsMargins(15, 12, 15, 12)
                
                time_lbl = QLabel(time_str)
                time_lbl.setStyleSheet("font-weight: bold; color: #e5e7eb; font-size: 14px;")
                time_lbl.setFixedWidth(60)

                info_lbl = QLabel(f"<b>{p_name}</b><br><span style='color:#9ca3af; font-size: 12px;'>Dr. {d_name} ile</span>")
                
                status_lbl = QLabel(status)
                status_lbl.setStyleSheet(f"color: {color}; font-weight: bold; font-size: 12px; background-color: rgba(255,255,255,0.05); padding: 4px 8px; border-radius: 4px;")
                status_lbl.setAlignment(Qt.AlignCenter)

                app_layout.addWidget(time_lbl)
                app_layout.addWidget(info_lbl)
                app_layout.addStretch()
                app_layout.addWidget(status_lbl)

                self.today_apps_layout.insertWidget(i, app_frame)

class AppointmentsPage(QWidget):
    def __init__(self, services):
        super().__init__()
        self.services = services
        self.all_appointments = []
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(30, 30, 30, 30)
        self.setup_ui()

    def setup_ui(self):
        header = QHBoxLayout()
        title = QLabel("Randevular")
        title.setObjectName("pageTitle")
        
        self.date_filter = QComboBox()
        self.date_filter.addItems(["Tüm Tarihler", "Bugün"])
        self.date_filter.currentIndexChanged.connect(self.apply_filters)
        
        self.status_filter = QComboBox()
        self.status_filter.addItems(["Tüm Durumlar", "PLANLANDI", "İPTAL EDİLDİ"])
        self.status_filter.currentIndexChanged.connect(self.apply_filters)
        
        self.add_btn = QPushButton("+ Randevu Ekle")
        self.add_btn.setObjectName("actionBtn")
        self.add_btn.clicked.connect(self.open_add_dialog)
        
        header.addWidget(title)
        header.addSpacing(20)
        header.addWidget(QLabel("Tarih:"))
        header.addWidget(self.date_filter)
        header.addSpacing(10)
        header.addWidget(QLabel("Durum:"))
        header.addWidget(self.status_filter)
        header.addStretch()
        header.addWidget(self.add_btn)
        self.layout.addLayout(header)
        # التحسين البصري: تقديم التاريخ على المعرفات
        self.table = TableWidget(["Tarih", "Hasta", "Doktor", "Durum", "ID", "İşlemler"])
        self.layout.addWidget(self.table)

    def open_add_dialog(self):
        patients = self.services['patient'].get_all_patients()
        doctors = self.services['doctor'].get_all_doctors()
        if not patients or not doctors:
            QMessageBox.warning(self, "Uyarı", "Lütfen önce en az bir hasta ve bir doktor ekleyin.")
            return
            
        dialog = AddAppointmentDialog(patients, doctors, self)
        if dialog.exec_() == QDialog.Accepted:
            p_id, d_id, dt_str = dialog.get_data()
            try:
                self.services['appointment'].add_appointment(p_id, d_id, dt_str)
                if hasattr(self.window(), 'refresh_all_data'):
                    self.window().refresh_all_data()
            except ValueError as ve:
                QMessageBox.warning(self, "Randevu Çakışması", str(ve))
            except Exception as e:
                QMessageBox.critical(self, "Hata", f"Randevu eklenemedi:\n{str(e)}")

    def refresh_data(self):
        self.all_appointments = self.services['appointment'].get_all_appointments()
        self.apply_filters()
        
    def create_action_widget(self, app_id, status):
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(5, 2, 5, 2)
        layout.setSpacing(8)
        layout.setAlignment(Qt.AlignCenter)
        
        cancel_btn = QPushButton("✖️")
        cancel_btn.setToolTip("Randevuyu İptal Et")
        cancel_btn.setFixedSize(28, 28)
        cancel_btn.setStyleSheet("background-color: #f59e0b; color: white; border-radius: 14px; font-size: 12px;")
        cancel_btn.setEnabled(status != "İPTAL EDİLDİ")
        cancel_btn.clicked.connect(lambda _, i=app_id: self.cancel_appointment(i))
        
        del_btn = QPushButton("🗑️")
        del_btn.setToolTip("Randevuyu Sil")
        del_btn.setFixedSize(28, 28)
        del_btn.setStyleSheet("background-color: #ef4444; color: white; border-radius: 14px; font-size: 14px;")
        del_btn.clicked.connect(lambda _, i=app_id: self.delete_appointment(i))
        
        layout.addWidget(cancel_btn)
        layout.addWidget(del_btn)
        return widget
        
    def cancel_appointment(self, app_id):
        reply = QMessageBox.question(self, "İptali Onayla", "Bu randevuyu iptal etmek istediğinize emin misiniz?", QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            try:
                self.services['appointment'].cancel_appointment(app_id)
                if hasattr(self.window(), 'refresh_all_data'):
                    self.window().refresh_all_data()
            except Exception as e:
                QMessageBox.critical(self, "Hata", str(e))
                
    def delete_appointment(self, app_id):
        reply = QMessageBox.question(self, "Silmeyi Onayla", "Bu randevu kalıcı olarak silinsin mi?", QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            try:
                self.services['appointment'].delete_appointment(app_id)
                if hasattr(self.window(), 'refresh_all_data'):
                    self.window().refresh_all_data()
            except Exception as e:
                QMessageBox.critical(self, "Hata", str(e))

    def apply_filters(self):
        today_str = QDateTime.currentDateTime().toString("yyyy-MM-dd")
        date_val = self.date_filter.currentText()
        status_val = self.status_filter.currentText()
        
        filtered_apps = []
        for a in self.all_appointments:
            if date_val == "Bugün" and not a.get_datetime().startswith(today_str):
                continue
            if status_val != "Tüm Durumlar" and a.get_status() != status_val:
                continue
            filtered_apps.append(a)
            
        data = [[a.get_datetime(), a.get_patient_id(), a.get_doctor_id(), a.get_status(), a.get_id(), self.create_action_widget(a.get_id(), a.get_status())] for a in filtered_apps]
        self.table.set_data(data)

class PatientsPage(QWidget):
    def __init__(self, services):
        super().__init__()
        self.services = services
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(30, 30, 30, 30)
        self.setup_ui()

    def setup_ui(self):
        header = QHBoxLayout()
        title = QLabel("Hastalar")
        title.setObjectName("pageTitle")
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("TC, ad veya telefona göre ara...")
        self.search_input.setFixedWidth(250)
        self.search_input.textChanged.connect(self.on_search)
        
        self.add_btn = QPushButton("+ Hasta Ekle")
        self.add_btn.setObjectName("actionBtn")
        self.add_btn.clicked.connect(self.open_add_dialog)
        
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.search_input)
        header.addSpacing(10)
        header.addWidget(self.add_btn)
        self.layout.addLayout(header)
        self.table = TableWidget(["ID", "TC Kimlik", "Ad", "Telefon", "Oluşturulma Tarihi", "İşlemler"])
        self.layout.addWidget(self.table)

    def open_add_dialog(self):
        dialog = AddPatientDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            tc, f_name, l_name, phone = dialog.get_data()
            if tc and f_name and l_name and phone:
                if not (tc.isdigit() and len(tc) == 11):
                    QMessageBox.warning(self, "Doğrulama Hatası", "TC Kimlik numarası 11 haneli rakamlardan oluşmalıdır.")
                    return
                if len(phone) < 10:
                    QMessageBox.warning(self, "Doğrulama Hatası", "Lütfen geçerli bir telefon numarası giriniz.")
                    return
                try:
                    self.services['patient'].add_patient(tc, f_name, l_name, phone)
                    if hasattr(self.window(), 'refresh_all_data'):
                        self.window().refresh_all_data()
                except Exception as e:
                    QMessageBox.critical(self, "Hata", f"Hasta eklenemedi:\n{str(e)}")
            else:
                QMessageBox.warning(self, "Uyarı", "Tüm alanlar zorunludur!")

    def create_action_widget(self, p_id):
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(5, 2, 5, 2)
        layout.setSpacing(8)
        layout.setAlignment(Qt.AlignCenter)
        
        edit_btn = QPushButton("✏️")
        edit_btn.setToolTip("Hastayı Düzenle")
        edit_btn.setFixedSize(28, 28)
        edit_btn.setStyleSheet("background-color: #3b82f6; color: white; border-radius: 14px; font-size: 14px;")
        edit_btn.clicked.connect(lambda _, i=p_id: self.edit_patient(i))
        
        del_btn = QPushButton("🗑️")
        del_btn.setToolTip("Hastayı Sil")
        del_btn.setFixedSize(28, 28)
        del_btn.setStyleSheet("background-color: #ef4444; color: white; border-radius: 14px; font-size: 14px;")
        del_btn.clicked.connect(lambda _, i=p_id: self.delete_patient(i))
        
        layout.addWidget(edit_btn)
        layout.addWidget(del_btn)
        return widget

    def edit_patient(self, p_id):
        patients = self.services['patient'].get_all_patients()
        patient = next((p for p in patients if p.get_id() == p_id), None)
        if not patient: return
        
        dialog = AddPatientDialog(self)
        dialog.setWindowTitle("Hastayı Düzenle")
        dialog.tc_input.setText(patient.get_tc_kimlik())
        dialog.f_name_input.setText(patient.get_first_name())
        dialog.l_name_input.setText(patient.get_last_name())
        dialog.phone_input.setText(patient.get_phone())
        
        if dialog.exec_() == QDialog.Accepted:
            tc, f_name, l_name, phone = dialog.get_data()
            if tc and f_name and l_name and phone:
                try:
                    self.services['patient'].update_patient(p_id, tc, f_name, l_name, phone)
                    if hasattr(self.window(), 'refresh_all_data'):
                        self.window().refresh_all_data()
                except Exception as e:
                    QMessageBox.critical(self, "Hata", f"Hasta güncellenemedi:\n{str(e)}")

    def delete_patient(self, p_id):
        reply = QMessageBox.question(self, "Silmeyi Onayla", "Bu hastayı silmek istediğinize emin misiniz?", QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            try:
                self.services['patient'].delete_patient(p_id)
                if hasattr(self.window(), 'refresh_all_data'):
                    self.window().refresh_all_data()
            except Exception as e:
                QMessageBox.critical(self, "Hata", f"Hasta silinemedi. Bağlı randevu olmadığından emin olun.\n\nDetay: {str(e)}")

    def on_search(self, text):
        if text.strip():
            patients = self.services['patient'].search_patient(text.strip())
        else:
            patients = self.services['patient'].get_all_patients()
        data = [[p.get_id(), p.get_tc_kimlik(), p.get_full_name(), p.get_phone(), p.get_created_at(), self.create_action_widget(p.get_id())] for p in patients]
        self.table.set_data(data)

    def refresh_data(self):
        patients = self.services['patient'].get_all_patients()
        data = [[p.get_id(), p.get_tc_kimlik(), p.get_full_name(), p.get_phone(), p.get_created_at(), self.create_action_widget(p.get_id())] for p in patients]
        self.table.set_data(data)

class DoctorsPage(QWidget):
    def __init__(self, services):
        super().__init__()
        self.services = services
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(30, 30, 30, 30)
        self.setup_ui()

    def setup_ui(self):
        header = QHBoxLayout()
        title = QLabel("Doktorlar")
        title.setObjectName("pageTitle")
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Ad veya uzmanlığa göre ara...")
        self.search_input.setFixedWidth(250)
        self.search_input.textChanged.connect(self.on_search)
        
        self.add_btn = QPushButton("+ Doktor Ekle")
        self.add_btn.setObjectName("actionBtn")
        self.add_btn.clicked.connect(self.open_add_dialog)
        
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.search_input)
        header.addSpacing(10)
        header.addWidget(self.add_btn)
        self.layout.addLayout(header)
        self.table = TableWidget(["ID", "Ad", "Uzmanlık", "Müsaitlik", "İşlemler"])
        self.layout.addWidget(self.table)

    def open_add_dialog(self):
        dialog = AddDoctorDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            f_name, l_name, spec, start, end = dialog.get_data()
            if f_name and l_name and spec:
                try:
                    self.services['doctor'].add_doctor(f_name, l_name, spec, start, end)
                    if hasattr(self.window(), 'refresh_all_data'):
                        self.window().refresh_all_data()
                except Exception as e:
                    QMessageBox.critical(self, "Hata", f"Doktor eklenemedi:\n{str(e)}")
            else:
                QMessageBox.warning(self, "Uyarı", "Tüm alanlar zorunludur!")

    def create_action_widget(self, d_id):
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(5, 2, 5, 2)
        layout.setSpacing(8)
        layout.setAlignment(Qt.AlignCenter)
        
        edit_btn = QPushButton("✏️")
        edit_btn.setToolTip("Doktoru Düzenle")
        edit_btn.setFixedSize(28, 28)
        edit_btn.setStyleSheet("background-color: #3b82f6; color: white; border-radius: 14px; font-size: 14px;")
        edit_btn.clicked.connect(lambda _, i=d_id: self.edit_doctor(i))
        
        del_btn = QPushButton("🗑️")
        del_btn.setToolTip("Doktoru Sil")
        del_btn.setFixedSize(28, 28)
        del_btn.setStyleSheet("background-color: #ef4444; color: white; border-radius: 14px; font-size: 14px;")
        del_btn.clicked.connect(lambda _, i=d_id: self.delete_doctor(i))
        
        layout.addWidget(edit_btn)
        layout.addWidget(del_btn)
        return widget

    def edit_doctor(self, d_id):
        doctors = self.services['doctor'].get_all_doctors()
        doctor = next((d for d in doctors if d.get_id() == d_id), None)
        if not doctor: return
        
        dialog = AddDoctorDialog(self)
        dialog.setWindowTitle("Doktoru Düzenle")
        dialog.f_name_input.setText(doctor.get_first_name())
        dialog.l_name_input.setText(doctor.get_last_name())
        dialog.spec_input.setText(doctor.get_specialization())
        dialog.from_input.setDateTime(QDateTime.fromString(doctor.get_available_from()))
        dialog.to_input.setDateTime(QDateTime.fromString(doctor.get_available_to()))
        
        if dialog.exec_() == QDialog.Accepted:
            f_name, l_name, spec, start, end = dialog.get_data()
            if f_name and l_name and spec:
                try:
                    self.services['doctor'].update_doctor(d_id, f_name, l_name, spec, start, end)
                    if hasattr(self.window(), 'refresh_all_data'):
                        self.window().refresh_all_data()
                except Exception as e:
                    QMessageBox.critical(self, "Hata", f"Doktor güncellenemedi:\n{str(e)}")

    def delete_doctor(self, d_id):
        reply = QMessageBox.question(self, "Silmeyi Onayla", "Bu doktoru silmek istediğinize emin misiniz?", QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            try:
                self.services['doctor'].delete_doctor(d_id)
                if hasattr(self.window(), 'refresh_all_data'):
                    self.window().refresh_all_data()
            except Exception as e:
                QMessageBox.critical(self, "Hata", f"Doktor silinemedi. Bağlı randevu olmadığından emin olun.\n\nDetay: {str(e)}")

    def on_search(self, text):
        doctors = self.services['doctor'].get_all_doctors()
        if text.strip():
            keyword = text.strip().lower()
            doctors = [d for d in doctors if keyword in d.get_full_name().lower() or keyword in d.get_specialization().lower()]
        data = [[d.get_id(), d.get_full_name(), d.get_specialization(), d.get_availability(), self.create_action_widget(d.get_id())] for d in doctors]
        self.table.set_data(data)

    def refresh_data(self):
        doctors = self.services['doctor'].get_all_doctors()
        data = [[d.get_id(), d.get_full_name(), d.get_specialization(), d.get_availability(), self.create_action_widget(d.get_id())] for d in doctors]
        self.table.set_data(data)

class MessagesPage(QWidget):
    def __init__(self, services):
        super().__init__()
        self.services = services
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(30, 30, 30, 30)
        self.layout.setSpacing(15)
        self.setup_ui()

    def setup_ui(self):
        title = QLabel("Genel Mesajlar")
        title.setObjectName("pageTitle")
        self.layout.addWidget(title)

        chat_container = QFrame()
        chat_container.setObjectName("card")
        chat_area_layout = QVBoxLayout(chat_container)
        chat_area_layout.setContentsMargins(10, 10, 10, 10)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        
        self.chat_widget = QWidget()
        self.chat_layout = QVBoxLayout(self.chat_widget)
        self.chat_layout.setSpacing(10)
        self.chat_layout.addStretch()
        
        self.scroll.setWidget(self.chat_widget)
        self.scroll.verticalScrollBar().rangeChanged.connect(
            lambda min, max: self.scroll.verticalScrollBar().setValue(max)
        )
        
        chat_area_layout.addWidget(self.scroll)
        self.layout.addWidget(chat_container, 1)

        input_frame = QFrame()
        input_layout = QHBoxLayout(input_frame)
        input_layout.setContentsMargins(0, 0, 0, 0)
        input_layout.setSpacing(10)

        self.msg_input = QLineEdit()
        self.msg_input.setPlaceholderText("Mesajınızı buraya yazın...")
        self.msg_input.returnPressed.connect(self.send_message)

        self.send_btn = QPushButton("Gönder")
        self.send_btn.setObjectName("actionBtn")
        self.send_btn.setFixedWidth(100)
        self.send_btn.clicked.connect(self.send_message)

        input_layout.addWidget(self.msg_input)
        input_layout.addWidget(self.send_btn)
        self.layout.addWidget(input_frame)

    def send_message(self):
        content = self.msg_input.text().strip()
        if content:
            sender_name = "Yönetici"
            try:
                self.services['note'].add_note(sender_name, content)
                self.msg_input.clear()
                self.refresh_data()
            except Exception as e:
                QMessageBox.critical(self, "Hata", f"Mesaj gönderilemedi:\n{str(e)}")

    def refresh_data(self):
        while self.chat_layout.count() > 1:
            child = self.chat_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        try:
            notes = self.services['note'].get_all_notes()
            for note in notes:
                # note row: (id, patient_name, note_content, timestamp)
                self.add_message_to_chat(note[1], note[2], note[3])
        except Exception as e:
            print(f"Mesajlar yüklenemedi: {e}")

    def add_message_to_chat(self, sender, content, timestamp):
        msg_widget = QFrame()
        msg_widget.setStyleSheet("background-color: #0f172a; border-radius: 8px;")
        msg_layout = QVBoxLayout(msg_widget)
        msg_layout.setSpacing(2)
        msg_layout.setContentsMargins(10, 8, 10, 8)

        header_layout = QHBoxLayout()
        sender_label = QLabel(f"<strong>{sender}</strong>")
        timestamp_label = QLabel(f"<small>{timestamp}</small>")
        timestamp_label.setStyleSheet("color: #9ca3af; background-color: transparent;")
        
        header_layout.addWidget(sender_label)
        header_layout.addStretch()
        header_layout.addWidget(timestamp_label)

        content_label = QLabel(content)
        content_label.setWordWrap(True)
        content_label.setStyleSheet("font-size: 14px; background-color: transparent;")

        msg_layout.addLayout(header_layout)
        msg_layout.addWidget(content_label)
        
        self.chat_layout.insertWidget(self.chat_layout.count() - 1, msg_widget)

class ReportsPage(QWidget):
    def __init__(self, services):
        super().__init__()
        self.services = services
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(30, 30, 30, 30)
        self.layout.setSpacing(20)
        self.setup_ui()

    def setup_ui(self):
        header_layout = QHBoxLayout()
        title = QLabel("Raporlar ve Analizler")
        title.setObjectName("pageTitle")
        
        self.export_btn = QPushButton("📥 CSV Olarak Dışa Aktar")
        self.export_btn.setObjectName("actionBtn")
        self.export_btn.clicked.connect(self.export_report)
        
        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(self.export_btn)
        
        self.layout.addLayout(header_layout)

        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(20)
        
        self.card_total_apps = CardWidget("Toplam Randevular (Tüm Zamanlar)", "0", "", "#10b981")
        self.card_today_apps = CardWidget("Bugünkü Randevular", "0", "", "#3b82f6")
        self.card_patients = CardWidget("Kayıtlı Toplam Hasta", "0", "", "#8b5cf6")
        self.card_doctors = CardWidget("Toplam Aktif Doktor", "0", "", "#f59e0b")

        self.grid_layout.addWidget(self.card_total_apps, 0, 0)
        self.grid_layout.addWidget(self.card_today_apps, 0, 1)
        self.grid_layout.addWidget(self.card_patients, 1, 0)
        self.grid_layout.addWidget(self.card_doctors, 1, 1)
        
        self.layout.addLayout(self.grid_layout)
        self.layout.addStretch()

    def refresh_data(self):
        all_apps = self.services['appointment'].get_all_appointments()
        today_apps = self.services['appointment'].get_today_appointments()
        patients = self.services['patient'].get_all_patients()
        doctors = self.services['doctor'].get_all_doctors()

        self.card_total_apps.update_value(str(len(all_apps)))
        self.card_today_apps.update_value(str(len(today_apps)))
        self.card_patients.update_value(str(len(patients)))
        self.card_doctors.update_value(str(len(doctors)))

    def export_report(self):
        options = QFileDialog.Options()
        file_path, _ = QFileDialog.getSaveFileName(self, "Raporu Kaydet", "Sistem_Raporu.csv", "CSV Dosyaları (*.csv);;Tüm Dosyalar (*)", options=options)
        if not file_path:
            return
            
        try:
            with open(file_path, mode='w', newline='', encoding='utf-8-sig') as file:
                writer = csv.writer(file)
                
                writer.writerow(["=== SİSTEM ÖZETİ ==="])
                writer.writerow(["Toplam Randevu", self.card_total_apps.num_lbl.text()])
                writer.writerow(["Bugünkü Randevular", self.card_today_apps.num_lbl.text()])
                writer.writerow(["Kayıtlı Toplam Hasta", self.card_patients.num_lbl.text()])
                writer.writerow(["Toplam Aktif Doktor", self.card_doctors.num_lbl.text()])
                writer.writerow([])
                
                writer.writerow(["=== DOKTORLAR ==="])
                writer.writerow(["ID", "Ad", "Uzmanlık", "Müsaitlik"])
                for d in self.services['doctor'].get_all_doctors():
                    writer.writerow([d.get_id(), d.get_full_name(), d.get_specialization(), d.get_availability()])
                writer.writerow([])
                
                writer.writerow(["=== HASTALAR ==="])
                writer.writerow(["ID", "TC Kimlik", "Ad", "Telefon", "Oluşturulma Tarihi"])
                for p in self.services['patient'].get_all_patients():
                    writer.writerow([p.get_id(), p.get_tc_kimlik(), p.get_full_name(), p.get_phone(), p.get_created_at()])
                writer.writerow([])
                
                writer.writerow(["=== RANDEVULAR ==="])
                writer.writerow(["ID", "Hasta ID", "Doktor ID", "Tarih", "Durum"])
                for a in self.services['appointment'].get_all_appointments():
                    writer.writerow([a.get_id(), a.get_patient_id(), a.get_doctor_id(), a.get_datetime(), a.get_status()])
                    
            QMessageBox.information(self, "Başarılı", "Rapor başarıyla dışa aktarıldı!")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Rapor dışa aktarılamadı:\n{str(e)}")

# =====================================================================
# MAIN WINDOW & ENTRY POINT
# =====================================================================
class MainWindow(QMainWindow):
    def __init__(self, services):
        super().__init__()
        self.services = services
        self.setWindowTitle("Doktor Randevu Yönetim Sistemi")
        self.setMinimumSize(1200, 800)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        
        self.main_layout = QHBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        self.sidebar = Sidebar()
        self.main_layout.addWidget(self.sidebar)

        self.stacked_widget = QStackedWidget()
        self.main_layout.addWidget(self.stacked_widget)

        self.dashboard_page = DashboardPage(self.services)
        self.appointments_page = AppointmentsPage(self.services)
        self.patients_page = PatientsPage(self.services)
        self.doctors_page = DoctorsPage(self.services)
        self.messages_page = MessagesPage(self.services)
        self.reports_page = ReportsPage(self.services)

        self.stacked_widget.addWidget(self.dashboard_page)
        self.stacked_widget.addWidget(self.appointments_page)
        self.stacked_widget.addWidget(self.patients_page)
        self.stacked_widget.addWidget(self.doctors_page)
        self.stacked_widget.addWidget(self.messages_page)
        self.stacked_widget.addWidget(self.reports_page)

        self.sidebar.page_changed.connect(self.switch_page)
        self.setStyleSheet(STYLESHEET)
        self.refresh_all_data()

    def switch_page(self, index):
        self.stacked_widget.setCurrentIndex(index)
        self.refresh_all_data()

    def refresh_all_data(self):
        self.dashboard_page.refresh_data()
        self.appointments_page.refresh_data()
        self.patients_page.refresh_data()
        self.doctors_page.refresh_data()
        self.messages_page.refresh_data()
        self.reports_page.refresh_data()

if __name__ == "__main__":
    services = initialize_system()
    app = QApplication(sys.argv)
    window = MainWindow(services)
    window.show()
    sys.exit(app.exec_())