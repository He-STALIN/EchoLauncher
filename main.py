from PyQt6.QtWidgets import QApplication, QMessageBox
from src import EchoLauncher, const, logger
from pathlib import Path
import sys
import os
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = Path(__file__).resolve().parent

if __name__ == "__main__":
    try:
        const.MC_DIR = f'{BASE_DIR}\\minecraft'
        const.MAIN_DIR = BASE_DIR
        app = QApplication(sys.argv)
        logger.info('Start EchoLauncher...')
        window = EchoLauncher()
        window.show()
        sys.exit(app.exec())
    except Exception as e:
        logger.fatal(f'Critical error in running launcher: {e}')