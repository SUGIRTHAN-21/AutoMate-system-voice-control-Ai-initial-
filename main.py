import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from ui.search_ui import SearchUI

def main():
    app = QApplication(sys.argv)
    app.setAttribute(Qt.AA_DisableWindowContextHelpButton)
    search_window = SearchUI()
    search_window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()