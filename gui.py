import sys
import time

from concurrent.futures import (
    ThreadPoolExecutor,
    as_completed
)

from PyQt6.QtCore import (
    Qt,
    QThread,
    pyqtSignal
)

from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QLineEdit,
    QTextEdit,
    QComboBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QFileDialog,
    QMessageBox,
)

import core.config as config

from core.downloader import download_proxies
from core.checker import check_proxy
from core.stats import stats


# ================= WORKER =================
class ScannerWorker(QThread):

    log_signal = pyqtSignal(str)
    stats_signal = pyqtSignal(dict)
    proxy_signal = pyqtSignal(dict)
    finished_signal = pyqtSignal()

    def __init__(self, host, port):
        super().__init__()

        self.host = host
        self.port = port

        self.running = True

    def stop(self):
        self.running = False

    def run(self):

        try:

            # reset stats
            stats.alive = 0
            stats.dead = 0
            stats.checked = 0

            self.log_signal.emit(
                "[*] Downloading proxy lists..."
            )

            proxies = download_proxies()

            self.log_signal.emit(
                f"[*] Loaded {len(proxies)} proxies"
            )

            for i in range(
                0,
                len(proxies),
                config.BATCH_SIZE
            ):

                if not self.running:
                    break

                batch = proxies[
                    i:i + config.BATCH_SIZE
                ]

                self.log_signal.emit(
                    f"[*] Batch {i // config.BATCH_SIZE + 1}"
                )

                with ThreadPoolExecutor(
                    max_workers=stats.current_threads
                ) as executor:

                    futures = [
                        executor.submit(
                            check_proxy,
                            proxy,
                            self.host,
                            self.port
                        )
                        for proxy in batch
                    ]

                    for future in as_completed(futures):

                        if not self.running:
                            break

                        try:

                            result = future.result()

                            if result:

                                self.proxy_signal.emit(result)

                        except Exception as e:

                            self.log_signal.emit(
                                f"[ERROR] {e}"
                            )

                self.stats_signal.emit({
                    "alive": stats.alive,
                    "dead": stats.dead,
                    "checked": stats.checked,
                    "cps": stats.cps(),
                    "threads": stats.current_threads
                })

                time.sleep(config.BATCH_PAUSE)

        except Exception as e:

            self.log_signal.emit(
                f"[FATAL] {e}"
            )

        self.finished_signal.emit()


# ================= GUI =================
class ProxyCheckerGUI(QWidget):

    def __init__(self):
        super().__init__()

        self.worker = None

        self.init_ui()

    # ================= UI =================
    def init_ui(self):

        self.setWindowTitle(
            "Minecraft Proxy Checker"
        )

        self.resize(1250, 780)

        self.setStyleSheet("""
            QWidget {
                background-color: #1e1e1e;
                color: white;
                font-family: Segoe UI;
                font-size: 13px;
            }

            QLineEdit, QTextEdit, QComboBox {
                background-color: #2a2a2a;
                border: 1px solid #3a3a3a;
                border-radius: 6px;
                padding: 8px;
                color: white;
            }

            QPushButton {
                background-color: #2f2f2f;
                border: 1px solid #444;
                border-radius: 6px;
                padding: 8px 14px;
                color: white;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #3a3a3a;
            }

            QTableWidget {
                background-color: #252526;
                border: 1px solid #3a3a3a;
                gridline-color: #3a3a3a;
            }

            QHeaderView::section {
                background-color: #2d2d30;
                border: none;
                padding: 8px;
                font-weight: bold;
            }
        """)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(12)

        # ===== TITLE =====
        title = QLabel("Minecraft Proxy Checker")

        title.setStyleSheet(
            "font-size: 24px; font-weight: bold;"
        )

        title.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        main_layout.addWidget(title)

        # ===== TOP BAR =====
        top_bar = QHBoxLayout()

        self.server_input = QLineEdit()

        self.server_input.setPlaceholderText(
            "Server IP or host..."
        )

        self.mode_box = QComboBox()

        self.mode_box.addItems([
            "FAST",
            "STRICT"
        ])

        self.start_btn = QPushButton("START")
        self.stop_btn = QPushButton("STOP")
        self.export_btn = QPushButton("EXPORT TXT")

        self.start_btn.clicked.connect(
            self.start_scan
        )

        self.stop_btn.clicked.connect(
            self.stop_scan
        )

        self.export_btn.clicked.connect(
            self.export_txt
        )

        top_bar.addWidget(self.server_input)
        top_bar.addWidget(self.mode_box)
        top_bar.addWidget(self.start_btn)
        top_bar.addWidget(self.stop_btn)
        top_bar.addWidget(self.export_btn)

        main_layout.addLayout(top_bar)

        # ===== STATS =====
        self.stats_label = QLabel(
            "Alive: 0 | Dead: 0 | Checked: 0 | CPS: 0/s"
        )

        self.stats_label.setStyleSheet(
            "padding: 8px; background:#252526; border:1px solid #3a3a3a;"
        )

        main_layout.addWidget(self.stats_label)

        # ===== TABLE =====
        self.proxy_table = QTableWidget()

        self.proxy_table.setColumnCount(4)

        self.proxy_table.setHorizontalHeaderLabels([
            "Proxy",
            "Ping",
            "Stability",
            "Score"
        ])

        self.proxy_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.proxy_table.verticalHeader().setVisible(False)

        main_layout.addWidget(self.proxy_table)

        # ===== LOGS =====
        self.logs = QTextEdit()
        self.logs.setReadOnly(True)
        self.logs.setMinimumHeight(150)

        main_layout.addWidget(self.logs)

        # ===== FOOTER =====
        footer = QLabel("Made by D3adCode")

        footer.setAlignment(
            Qt.AlignmentFlag.AlignRight
        )

        footer.setStyleSheet(
            "color: gray; font-size: 11px;"
        )

        main_layout.addWidget(footer)

        self.setLayout(main_layout)

    # ================= START =================
    def start_scan(self):

        server = self.server_input.text().strip()

        if not server:

            QMessageBox.warning(
                self,
                "Error",
                "Enter server IP"
            )

            return

        if ":" in server:
            host, port = server.split(":")
            port = int(port)
        else:
            host = server
            port = 25565

        config.MODE = self.mode_box.currentText()

        self.proxy_table.setRowCount(0)

        self.worker = ScannerWorker(
            host,
            port
        )

        self.worker.log_signal.connect(
            self.add_log
        )

        self.worker.stats_signal.connect(
            self.update_stats
        )

        self.worker.proxy_signal.connect(
            self.add_proxy
        )

        self.worker.finished_signal.connect(
            self.scan_finished
        )

        self.worker.start()

        self.add_log("[*] Scanner started")

    # ================= STOP =================
    def stop_scan(self):

        if self.worker:
            self.worker.stop()

            self.add_log(
                "[!] Scanner stopped"
            )

    # ================= LOGS =================
    def add_log(self, text):

        timestamp = time.strftime("%H:%M:%S")

        self.logs.append(
            f"[{timestamp}] {text}"
        )

    # ================= STATS =================
    def update_stats(self, data):

        self.stats_label.setText(
            f"Alive: {data['alive']} | "
            f"Dead: {data['dead']} | "
            f"Checked: {data['checked']} | "
            f"CPS: {data['cps']} | "
            f"Threads: {data['threads']}"
        )

    # ================= TABLE =================
    def add_proxy(self, proxy_data):

        row = self.proxy_table.rowCount()

        self.proxy_table.insertRow(row)

        values = [
            proxy_data['proxy'],
            str(proxy_data['ping']),
            proxy_data['stability'],
            str(proxy_data['score'])
        ]

        for col, value in enumerate(values):

            item = QTableWidgetItem(value)

            self.proxy_table.setItem(
                row,
                col,
                item
            )

    # ================= EXPORT =================
    def export_txt(self):

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Export TXT",
            "alive_proxies.txt",
            "Text Files (*.txt)"
        )

        if not path:
            return

        try:

            with open(path, "w", encoding="utf-8") as f:

                for row in range(
                    self.proxy_table.rowCount()
                ):

                    proxy_item = self.proxy_table.item(row, 0)
                    ping_item = self.proxy_table.item(row, 1)

                    if not proxy_item or not ping_item:
                        continue

                    proxy = proxy_item.text()
                    ping = ping_item.text()

                    f.write(
                        f"{proxy} | {ping} |\n"
                    )

            self.add_log(
                "[+] Export complete"
            )

        except Exception as e:

            self.add_log(
                f"[ERROR] Export failed: {e}"
            )

    # ================= FINISHED =================
    def scan_finished(self):

        self.add_log(
            "[+] Scan finished"
        )


# ================= MAIN =================
app = QApplication(sys.argv)

window = ProxyCheckerGUI()
window.show()

sys.exit(app.exec())