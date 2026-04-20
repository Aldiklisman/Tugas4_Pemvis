import sys
import os
import re
import datetime
from typing import Optional

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QLabel,
    QLineEdit,
    QSpinBox,
    QComboBox,
    QPushButton,
    QHBoxLayout,
    QVBoxLayout,
    QFormLayout,
    QMessageBox,
    QAbstractItemView,
    QTableWidget,
    QTableWidgetItem,
)
from PySide6.QtCore import Qt

from db import Database

# Edit these constants with your real name and NIM
USER_NAME = "Mohammad Klisman Reynaldi"
USER_NIM = "F1D022063"


class MainWindow(QMainWindow):
    def __init__(self, db_path: str = "buku.db"):
        super().__init__()
        self.setWindowTitle("Aplikasi Buku - CRUD (PySide6 + SQLite)")
        self.db = Database(db_path)

        # central widget
        self._build_ui()
        self._load_styles()
        self._load_table()

        # status bar
        self.statusBar().showMessage(f"{USER_NAME} | NIM: {USER_NIM}")

        # menu
        self._build_menu()

    def _build_menu(self):
        menubar = self.menuBar()
        file_menu = menubar.addMenu("File")
        exit_action = file_menu.addAction("Keluar")
        exit_action.triggered.connect(self.close)

        help_menu = menubar.addMenu("Bantuan")
        about_action = help_menu.addAction("Tentang")
        about_action.triggered.connect(self._show_about)
        versi_action = help_menu.addAction("Versi")
        versi_action.triggered.connect(lambda: QMessageBox.information(self, "Versi", "Versi 1.0"))

    def _show_about(self):
        QMessageBox.information(self, "Tentang", f"Aplikasi CRUD Buku\n{USER_NAME} | NIM: {USER_NIM}")

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        form = QFormLayout()

        self.input_kode = QLineEdit()
        self.input_judul = QLineEdit()
        self.input_pengarang = QLineEdit()

        self.input_tahun = QSpinBox()
        self.input_tahun.setRange(1900, 2100)
        self.input_tahun.setValue(datetime.date.today().year)

        self.input_stok = QSpinBox()
        self.input_stok.setRange(0, 1000000)
        self.input_stok.setValue(0)

        self.input_kategori = QComboBox()
        self.input_kategori.addItems(["Pemrograman", "Jaringan", "Desain"])

        form.addRow("Kode Buku:", self.input_kode)
        form.addRow("Judul Buku:", self.input_judul)
        form.addRow("Pengarang:", self.input_pengarang)
        form.addRow("Tahun Terbit:", self.input_tahun)
        form.addRow("Stok:", self.input_stok)
        form.addRow("Kategori:", self.input_kategori)

        # buttons
        btn_layout = QHBoxLayout()
        self.btn_save = QPushButton("Simpan")
        self.btn_clear = QPushButton("Bersihkan Form")
        self.btn_delete = QPushButton("Hapus")
        self.btn_delete.setObjectName("btnDelete")

        btn_layout.addWidget(self.btn_save)
        btn_layout.addWidget(self.btn_delete)
        btn_layout.addWidget(self.btn_clear)

        # table
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["Kode", "Judul", "Pengarang", "Tahun", "Stok", "Kategori"])
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)

        self.table.cellDoubleClicked.connect(self._on_table_double_click)

        # connect
        self.btn_save.clicked.connect(self._on_save)
        self.btn_clear.clicked.connect(self._clear_form)
        self.btn_delete.clicked.connect(self._on_delete)

        left_layout = QVBoxLayout()
        left_layout.addLayout(form)
        left_layout.addLayout(btn_layout)

        main_layout = QHBoxLayout()
        main_layout.addLayout(left_layout, 0)
        main_layout.addWidget(self.table, 1)

        central.setLayout(main_layout)

    def _load_styles(self):
        qss_path = os.path.join(os.path.dirname(__file__), "styles.qss")
        if os.path.exists(qss_path):
            with open(qss_path, "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())

    def _validate_form(self) -> Optional[str]:
        kode = self.input_kode.text().strip()
        judul = self.input_judul.text().strip()
        pengarang = self.input_pengarang.text().strip()
        if not kode:
            return "Kode Buku harus diisi"
        # Kode: hanya alfanumerik (huruf + angka) tanpa spasi
        if not re.match(r'^[A-Za-z0-9]+$', kode):
            return "Kode Buku hanya boleh berisi huruf dan/atau angka, tanpa spasi"
        if not judul:
            return "Judul Buku harus diisi"
        if not pengarang:
            return "Pengarang harus diisi"
        # Pengarang: setidaknya 2 kata (nama lengkap)
        if len(pengarang.split()) < 2:
            return "Masukkan nama lengkap pengarang (nama dan keluarga)"
        # tahun and stok are QSpinBox so already numeric
        return None

    def _on_save(self):
        err = self._validate_form()
        if err:
            QMessageBox.warning(self, "Validasi", err)
            return

        kode = self.input_kode.text().strip()
        judul = self.input_judul.text().strip()
        pengarang = self.input_pengarang.text().strip()
        tahun = int(self.input_tahun.value())
        stok = int(self.input_stok.value())
        kategori = self.input_kategori.currentText()

        try:
            if self.db.exists(kode):
                reply = QMessageBox.question(
                    self,
                    "Update",
                    f"Kode {kode} sudah ada. Update data?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                )
                if reply == QMessageBox.StandardButton.Yes:
                    # update
                    self.db.update(kode, (judul, pengarang, tahun, stok, kategori))
                else:
                    return
            else:
                # insert
                self.db.insert((kode, judul, pengarang, tahun, stok, kategori))
        except Exception as e:
            QMessageBox.critical(self, "Database Error", str(e))
            return

        self._load_table()
        self._clear_form()
        QMessageBox.information(self, "Sukses", "Data berhasil disimpan")

    def _on_delete(self):
        kode = self.input_kode.text().strip()
        if not kode:
            QMessageBox.warning(self, "Hapus", "Pilih atau isi Kode Buku untuk menghapus")
            return

        if not self.db.exists(kode):
            QMessageBox.information(self, "Hapus", "Data tidak ditemukan")
            return
        reply = QMessageBox.question(self, "Hapus", f"Hapus data dengan kode {kode}?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.db.delete(kode)
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))
                return
            self._load_table()
            self._clear_form()

    def _clear_form(self):
        self.input_kode.setText("")
        self.input_judul.setText("")
        self.input_pengarang.setText("")
        self.input_tahun.setValue(datetime.date.today().year)
        self.input_stok.setValue(0)
        self.input_kategori.setCurrentIndex(0)

    def _load_table(self):
        rows = self.db.get_all()
        self.table.setRowCount(0)
        for row_data in rows:
            row = self.table.rowCount()
            self.table.insertRow(row)
            for col, val in enumerate(row_data):
                item = QTableWidgetItem(str(val))
                if col in (3, 4):
                    item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(row, col, item)

    def _on_table_double_click(self, row, column):
        kode_item = self.table.item(row, 0)
        if not kode_item:
            return
        kode = kode_item.text()
        record = self.db.get(kode)
        if record:
            self.input_kode.setText(record[0])
            self.input_judul.setText(record[1])
            self.input_pengarang.setText(record[2])
            self.input_tahun.setValue(int(record[3]))
            self.input_stok.setValue(int(record[4]))
            idx = self.input_kategori.findText(record[5])
            if idx >= 0:
                self.input_kategori.setCurrentIndex(idx)

    def closeEvent(self, event):
        self.db.close()
        super().closeEvent(event)


def main():
    app = QApplication(sys.argv)
    w = MainWindow()
    w.resize(900, 500)
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
