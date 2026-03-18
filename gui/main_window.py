from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QGroupBox, QGridLayout
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from engine.core import BotEngine
from engine.config import ConfigManager
from engine.stats import StatsManager
from engine.detector import GameState

class MainWindow(QMainWindow):
    _state_signal = pyqtSignal(object)  # carries GameState

    def __init__(self):
        super().__init__()
        self.config_mgr = ConfigManager()
        self.stats_mgr = StatsManager()
        self.bot = BotEngine(self.config_mgr.config, self.stats_mgr)
        self._setup_ui()
        self._state_signal.connect(self._apply_state_label)
        self.bot.on_state_change = lambda s: self._state_signal.emit(s)
        self._timer = QTimer()
        self._timer.timeout.connect(self._refresh_stats)
        self._timer.start(1000)
        from gui.tray import TrayIcon
        self._tray = TrayIcon(self)
        self._tray.show()

    def _setup_ui(self):
        self.setWindowTitle("FCO Bot")
        self.setMinimumSize(420, 320)
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        self.lbl_status = QLabel("Status: Stopped")
        self.lbl_status.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.lbl_status)

        ctrl = QHBoxLayout()
        self.btn_start = QPushButton("Start")
        self.btn_stop = QPushButton("Stop")
        self.btn_settings = QPushButton("Settings")
        self.btn_stop.setEnabled(False)
        self.btn_start.clicked.connect(self._start)
        self.btn_stop.clicked.connect(self._stop)
        self.btn_settings.clicked.connect(self._open_settings)
        ctrl.addWidget(self.btn_start)
        ctrl.addWidget(self.btn_stop)
        ctrl.addWidget(self.btn_settings)
        layout.addLayout(ctrl)

        stats_box = QGroupBox("Statistics")
        grid = QGridLayout(stats_box)
        self.lbl_total   = QLabel("Matches: 0")
        self.lbl_wins    = QLabel("Wins: 0")
        self.lbl_draws   = QLabel("Draws: 0")
        self.lbl_losses  = QLabel("Losses: 0")
        self.lbl_streak  = QLabel("Streak: -")
        grid.addWidget(self.lbl_total,  0, 0)
        grid.addWidget(self.lbl_wins,   0, 1)
        grid.addWidget(self.lbl_draws,  1, 0)
        grid.addWidget(self.lbl_losses, 1, 1)
        grid.addWidget(self.lbl_streak, 2, 0, 1, 2)
        layout.addWidget(stats_box)

    def _start(self):
        self.bot.start()
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.lbl_status.setText("Status: Running")

    def _stop(self):
        self.bot.stop()
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.lbl_status.setText("Status: Stopped")

    def _apply_state_label(self, state: GameState):
        self.lbl_status.setText(f"Status: {state.name}")

    def _refresh_stats(self):
        s = dict(self.stats_mgr.stats)  # shallow copy avoids torn reads
        self.lbl_total.setText(f"Matches: {s['total']}")
        self.lbl_wins.setText(f"Wins: {s['wins']}")
        self.lbl_draws.setText(f"Draws: {s['draws']}")
        self.lbl_losses.setText(f"Losses: {s['losses']}")
        self.lbl_streak.setText(f"Streak: {s['current_streak']}x {s['streak_type']}")

    def _open_settings(self):
        from gui.settings_dialog import SettingsDialog
        dlg = SettingsDialog(self.config_mgr, self)
        if dlg.exec_():
            self.bot.stop()
            self.bot = BotEngine(self.config_mgr.config, self.stats_mgr)
            self.bot.on_state_change = lambda s: self._state_signal.emit(s)
            self.btn_start.setEnabled(True)
            self.btn_stop.setEnabled(False)

    def closeEvent(self, event):
        self.bot.stop()
        super().closeEvent(event)
