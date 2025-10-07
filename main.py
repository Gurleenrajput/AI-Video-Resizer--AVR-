import sys
from PySide6.QtWidgets import QApplication, QMessageBox
from gui_resizer import VideoResizerGUI
from utils import check_ffmpeg_tools

def main():
    check = check_ffmpeg_tools()
    app = QApplication(sys.argv)
    if not check['success']:
        QMessageBox.critical(None, "FFmpeg Tools Missing", check['message'])
        sys.exit(1)

    win = VideoResizerGUI()
    win.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
