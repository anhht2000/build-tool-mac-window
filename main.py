import sys, logging
from PyQt5.QtWidgets import QApplication, QLabel

logging.basicConfig(
    filename="app.log",
    level=logging.DEBUG,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

def main():
    app = QApplication(sys.argv)
    label = QLabel("FCO Bot - Starting...")
    label.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
