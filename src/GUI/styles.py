def get_style(theme="Тёмная"):
    if theme == "Тёмная":
        return """
            QWidget {
                background-color: #0f1114;
                color: #e6eef8;
            }
            QLabel, QPushButton, QComboBox, QLineEdit, QTabBar {
                color: #e6eef8;
            }
            QComboBox, QLineEdit {
                background-color: #1c1e22;
                border: 1px solid #2a2a2a;
                border-radius: 12px;
                padding: 6px;
            }
            QTabWidget::pane {
                background-color: #1c1e22;
                border-radius: 16px;
                border: 1px solid #2a2a2a;
            }
            QTabBar::tab {
                background-color: #24262a;
                color: #9aa0a6;
                padding: 8px 16px;
                border-top-left-radius: 12px;
                border-top-right-radius: 12px;
            }
            QTabBar::tab:selected {
                background-color: #4b93ff;
                color: white;
            }
            QPushButton {
                background-color: #4b93ff;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 10px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2f6eff;
            }
            QSpinBox {
                background-color: #1c1e22;
                border: 1px solid #2a2a2a;
                border-radius: 12px;
                padding: 6px;
                color: #e6eef8;
                min-width: 120px;
            }

            QSpinBox::up-button, QSpinBox::down-button {
                background-color: #2a2a2a;
                border-radius: 8px;
                width: 24px;
                margin: 2px;
            }

            QSpinBox::up-button:hover, QSpinBox::down-button:hover {
                background-color: #4b93ff;
            }

            QSpinBox::up-button:pressed, QSpinBox::down-button:pressed {
                background-color: #2f6eff;
            }

            QSpinBox::up-arrow {
                image: url(./data/icons/up.svg);
                width: 12px;
                height: 12px;
            }

            QSpinBox::down-arrow {
                image: url(./data/icons/down.svg);
                width: 12px;
                height: 12px;
            }
            QProgressBar {
                border: 1px solid #2a2a2a;
                border-radius: 12px;
                background-color: #1c1e22;
                text-align: center;
                color: #e6eef8;
                height: 12px;
                max-width: 200px;
            }

            QProgressBar::chunk {
                background-color: #4b93ff;
                border-radius: 12px;
            }
            QCheckBox {
                color: #e6eef8;
                spacing: 8px;
            }

            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border-radius: 4px;
                border: 1px solid #2a2a2a;
                background-color: #1c1e22;
            }

            QCheckBox::indicator:hover {
                border-color: #4b93ff;
            }

            QCheckBox::indicator:checked {
                background-color: #4b93ff;
                border-color: #4b93ff;
                image: url(./data/icons/check.svg);
            }

            QCheckBox::indicator:checked:hover {
                background-color: #2f6eff;
            }
            QTabWidget::tab-bar {
                alignment: center;
            }
            QComboBox QAbstractItemView {
                background-color: #1c1e22;
                border: 1px solid #2a2a2a;
                border-radius: 12px;
            }
            QScrollBar:vertical {
                width: 8px;
                background: #1c1e22;
                background: rgb(45, 45, 68);
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                min-height: 30px;
                background: #4b93ff;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical:hover {
                background: #2f6eff;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """
    elif theme == "Светлая":
        return """
            QWidget {
                background-color: #f5f5f5;
                color: #1c1e22;
            }
            QLabel, QPushButton, QComboBox, QLineEdit, QTabBar {
                color: #1c1e22;
            }
            QComboBox, QLineEdit {
                background-color: #ffffff;
                border: 1px solid #cccccc;
                border-radius: 12px;
                padding: 6px;
            }
            QTabWidget::pane {
                background-color: #ffffff;
                border-radius: 16px;
                border: 1px solid #cccccc;
            }
            QTabBar::tab {
                background-color: #e0e0e0;
                color: #1c1e22;
                padding: 8px 16px;
                border-top-left-radius: 12px;
                border-top-right-radius: 12px;
            }
            QTabBar::tab:selected {
                background-color: #4b93ff;
                color: white;
            }
            QPushButton {
                background-color: #4b93ff;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 10px;
            }
            QProgressBar {
                border: 1px solid #cccccc;
                border-radius: 12px;
                background-color: #ffffff;
                color: #1c1e22;
            }
            QProgressBar::chunk {
                background-color: #4b93ff;
                border-radius: 12px;
            }
            QTabWidget::tab-bar {
                alignment: center;
            }
        """

    elif theme == "Синяя":
        return """
            QWidget {
                background-color: #0a1a2e;
                color: #e6eef8;
            }
            QLabel, QPushButton, QComboBox, QLineEdit, QTabBar {
                color: #e6eef8;
            }
            QComboBox, QLineEdit {
                background-color: #0f2440;
                border: 1px solid #2a4a6e;
                border-radius: 12px;
                padding: 6px;
            }
            QTabWidget::pane {
                background-color: #0f2440;
                border-radius: 16px;
                border: 1px solid #2a4a6e;
            }
            QTabBar::tab {
                background-color: #0d1f38;
                color: #9aa0a6;
                padding: 8px 16px;
                border-top-left-radius: 12px;
                border-top-right-radius: 12px;
            }
            QTabBar::tab:selected {
                background-color: #4b93ff;
                color: white;
            }
            QPushButton {
                background-color: #4b93ff;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 10px;
            }
            QPushButton:hover {
                background-color: #2f6eff;
            }
            QProgressBar::chunk {
                background-color: #4b93ff;
                border-radius: 12px;
            }
            QCheckBox::indicator:checked {
                background-color: #4b93ff;
                border-color: #4b93ff;
            }
            QTabWidget::tab-bar {
                alignment: center;
            }
        """

    elif theme == "Красная":
        return """
            QWidget {
                background-color: #1a0a0a;
                color: #ffcccc;
            }
            QLabel, QPushButton, QComboBox, QLineEdit, QTabBar {
                color: #ffcccc;
            }
            QComboBox, QLineEdit {
                background-color: #2e0f0f;
                border: 1px solid #6e2a2a;
                border-radius: 12px;
                padding: 6px;
            }
            QTabWidget::pane {
                background-color: #2e0f0f;
                border-radius: 16px;
                border: 1px solid #6e2a2a;
            }
            QTabBar::tab {
                background-color: #380d0d;
                color: #ff9a9a;
                padding: 8px 16px;
                border-top-left-radius: 12px;
                border-top-right-radius: 12px;
            }
            QTabBar::tab:selected {
                background-color: #ff4d4d;
                color: white;
            }
            QPushButton {
                background-color: #ff4d4d;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 10px;
            }
            QProgressBar::chunk {
                background-color: #ff4d4d;
            }
            QTabWidget::tab-bar {
                alignment: center;
            }
        """

    elif theme == "Фиолетовая":
        return """
            QWidget {
                background-color: #1a0a2e;
                color: #e6ccff;
            }
            QLabel, QPushButton, QComboBox, QLineEdit, QTabBar {
                color: #e6ccff;
            }
            QComboBox, QLineEdit {
                background-color: #2e0f40;
                border: 1px solid #6e2a8a;
                border-radius: 12px;
                padding: 6px;
            }
            QTabWidget::pane {
                background-color: #2e0f40;
                border-radius: 16px;
                border: 1px solid #6e2a8a;
            }
            QTabBar::tab {
                background-color: #380d4a;
                color: #cc99ff;
                padding: 8px 16px;
                border-top-left-radius: 12px;
                border-top-right-radius: 12px;
            }
            QTabBar::tab:selected {
                background-color: #aa66ff;
                color: white;
            }
            QPushButton {
                background-color: #aa66ff;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 10px;
            }
            QProgressBar::chunk {
                background-color: #aa66ff;
            }
            QTabWidget::tab-bar {
                alignment: center;
            }
        """

    return ""