from PyQt5.QtWidgets import QSystemTrayIcon, QMenu, QAction, QApplication
from PyQt5.QtGui import QIcon

class TrayIcon(QSystemTrayIcon):
    def __init__(self, main_window):
        icon = QIcon("assets/icon.png")
        super().__init__(icon, main_window)
        self.main_window = main_window
        self.setToolTip("FCO Bot")
        menu = QMenu()
        menu.addAction(QAction("Show", self, triggered=main_window.show))
        menu.addSeparator()
        menu.addAction(QAction("Quit", self, triggered=lambda: QApplication.instance().quit()))
        self.setContextMenu(menu)
        self.activated.connect(self._on_activated)

    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.DoubleClick:
            self.main_window.show()
            self.main_window.raise_()
