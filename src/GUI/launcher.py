from src.game.minecraft import launch_minecraft, get_versions, InstallThread, get_loaders, get_support_ver, install_loader, MonitorThread, launch_build
from PyQt6.QtGui import QIcon, QPixmap
from src.settings import SettingsManager
from .styles import get_style
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from src.utils import logger
from src.auth.accountManager import AccountManager
from src.const import const
import json, os, time

versions = get_versions()
class EchoLauncher(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("EchoLauncher")
        self.setFixedSize(900, 500)
        self.setWindowIcon(QIcon("data/icons/favicon.ico"))
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)

        self.settings = SettingsManager()
        self.accounts = AccountManager()
        self.install_thread = None
        self.setup_ui()
        self.load_settings()
        self.check_setup()
        self.update_playtime_display()

    def setup_ui(self):
        # Центральный виджет
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Строка заголовка
        title_bar = QWidget()
        title_bar.setFixedHeight(40)
        title_bar.setStyleSheet("background-color: #1c1e22;")
        title_layout = QHBoxLayout(title_bar)
        title_layout.setContentsMargins(10, 0, 10, 0)
        title_label = QLabel("EchoLauncher")
        title_label.setStyleSheet("color: white; font-weight: bold;")

        restart_btn = QPushButton("↺")
        restart_btn.clicked.connect(self.restart)
        minimize_btn = QPushButton("─")
        minimize_btn.clicked.connect(self.showMinimized)
        close_btn = QPushButton("✕")
        close_btn.clicked.connect(self.close)

        for btn in [restart_btn, minimize_btn, close_btn]:
            btn.setFixedSize(30, 30)
            btn.setStyleSheet("""
                QPushButton {
                    background: transparent;
                    color: #9aa0a6;
                    border: none;
                }
                QPushButton:hover {
                    background: rgba(255,255,255,0.1);
                    color: white;
                }
            """)

        title_layout.addWidget(title_label)
        title_layout.addStretch()
        title_layout.addWidget(restart_btn)
        title_layout.addWidget(minimize_btn)
        title_layout.addWidget(close_btn)
        self.title = title_bar
        main_layout.addWidget(title_bar)

        # Контейнер для левой и правой панелей
        content_container = QWidget()
        content_layout = QHBoxLayout(content_container)
        content_layout.setContentsMargins(16, 16, 16, 16)
        content_layout.setSpacing(16)

        # Левая панель
        left_panel = QWidget()
        left_panel.setFixedWidth(200)
        left_layout = QVBoxLayout(left_panel)
        icon = QLabel()
        icon.setPixmap(QPixmap("data/icons/favicon.svg").scaled(120, 120))
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(icon)
        left_layout.addStretch()
        left_layout.addWidget(QLabel("Версия"))
        self.version_combo = QComboBox()
        self.version_combo.addItems(versions)
        self.version_combo.activated.connect(self.check_setup)
        self.version_combo.activated.connect(self.save_settings)
        left_layout.addWidget(self.version_combo)

        left_layout.addSpacing(20)
        acc_title = QLabel("Аккаунт")
        acc_title.setStyleSheet('qproperty-alignment: AlignCenter;')
        left_layout.addWidget(acc_title)
        self.username = QLineEdit()
        self.username.setPlaceholderText("EL_EXAMPLE")
        self.username.setStyleSheet('qproperty-alignment: AlignCenter;')
        self.username.setReadOnly(True)
        left_layout.addWidget(self.username)

        left_layout.addStretch()
        self.kill_btn = QPushButton('Закрыть игру')
        self.kill_btn.setVisible(False)
        self.kill_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: 1px solid #ff4d4d;
                color: #ff4d4d;
            }
            QPushButton:hover {
                background-color: #ff4d4d;
                color: white;
            }
        """)
        self.kill_btn.clicked.connect(self.kill_game)
        self.play_btn = QPushButton("Играть")
        left_layout.addWidget(self.play_btn)
        left_layout.addWidget(self.kill_btn)
        self.start_state = QLabel('✓ Все готово к запуску')
        self.start_state.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(self.start_state)
        self.install_progressbar = QProgressBar()
        self.install_progressbar.hide()
        left_layout.addWidget(self.install_progressbar)

        content_layout.addWidget(left_panel)

        # Правая панель (вкладки)
        self.tabs = QTabWidget()
        self.tabs.addTab(self.create_main_tab(), "Главная")
        self.tabs.addTab(self.create_account_tab(), "Аккаунт")
        self.tabs.addTab(self.create_assemblies_tab(), "Сборки")
        self.tabs.addTab(self.create_about_tab(), "О нас")
        self.tabs.addTab(self.create_settings_tab(), "Настройки")
        content_layout.addWidget(self.tabs, 5)

        main_layout.addWidget(content_container)

        self.setStyleSheet(get_style())

    def create_main_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        welcome = QLabel(f"Добро пожаловать, {self.settings.get('username', 'Игрок')}!")
        welcome.setStyleSheet("font-size: 20px; font-weight: bold;")
        layout.addWidget(welcome)
        self.playout_label = QLabel('Наиграно: ')
        layout.addWidget(self.playout_label)
        layout.addStretch(2)
        news_title = QLabel('Версии')
        news_title.setStyleSheet("font-size: 15px; font-weight: bold;")
        layout.addWidget(news_title)
        layout.addWidget(QLabel('Версия 0.5 - мелкие улучшения'))
        layout.addWidget(QLabel('Версия 0.4 - включена работа minecraft'))
        layout.addWidget(QLabel('Версия 0.3 - улучшенный интерейс'))
        layout.addWidget(QLabel('Версия 0.2 - обновление системы параметров'))
        layout.addWidget(QLabel('Версия 0.1 - зарождение лаунчера'))
        layout.addStretch(12)

        return tab

    def create_account_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        #* DropDown меню со списком аккаунтов
        asdf = QHBoxLayout()
        asdf.addWidget(QLabel("Аккаунт"))
        asdf.addStretch()
        self.change_account = QComboBox()
        self.change_account.setFixedWidth(320)
        self.change_account.addItems(self.accounts.get_accounts())
        self.change_account.currentIndexChanged.connect(self.update_account_info)
        asdf.addWidget(self.change_account)
        layout.addLayout(asdf)

        title = QLabel("Данные аккаунта")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-weight: bold;")
        layout.addWidget(title)

        #* Строка с никнейном пользователя
        username_tab = QHBoxLayout()
        username_tab.addWidget(QLabel("Никнейм:  "))

        self.username_input = QLineEdit()
        self.username_input.setReadOnly(True)
        self.username_input.setPlaceholderText('EL_EXAMPLE')
        self.username_input.setStyleSheet("font-weight: bold;")
        self.username_input.textChanged.connect(self.update_username)
        username_tab.addWidget(self.username_input)
        layout.addLayout(username_tab)

        #* Тип аккаунта
        type_tab = QHBoxLayout()
        type_tab.addWidget(QLabel("Тип аккаунта:  "))
        self.account_type = QLabel()
        type_tab.addWidget(self.account_type)
        layout.addLayout(type_tab)

        tech_tab = QHBoxLayout()
        tech_tab.addWidget(QLabel("UUID:  "))
        self.uuid_input = QLabel()
        tech_tab.addWidget(self.uuid_input)
        layout.addLayout(tech_tab)

        layout.addStretch()
        create_account_btn = QPushButton("Создать аккаунт")
        create_account_btn.clicked.connect(self.create_new_account)
        layout.addWidget(create_account_btn)
        return tab
    
    def create_about_tab(self):
        """
        Создает вкладку "О нас"
        """
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # Автор
        author_box = QGroupBox("Автор")
        author_layout = QVBoxLayout(author_box)
        author_label = QLabel(f'{const.AUTHOR} [{const.AUTHOR_NICKNAME}]')
        author_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        author_label.setStyleSheet('font-weight: bold')
        author_layout.addWidget(author_label)
        layout.addWidget(author_box)

        # Версия
        ver_box = QGroupBox("Версия лаунчера")
        ver_layout = QVBoxLayout(ver_box)
        ver_label = QLabel(str(const.LAUNCHER_VER))
        ver_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ver_label.setStyleSheet('font-weight: bold')
        ver_layout.addWidget(ver_label)
        layout.addWidget(ver_box)

        # Команда
        team_box = QGroupBox("Команда")
        team_layout = QVBoxLayout(team_box)

        team_label = QLabel(f"Кодеры: {const.AUTHOR}")
        team_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        team_label.setStyleSheet('font-weight: bold')
        team_layout.addWidget(team_label)

        coder1 = QLabel("Тестеры: naletovps")
        coder1.setAlignment(Qt.AlignmentFlag.AlignCenter)
        coder1.setStyleSheet('font-weight: bold')
        team_layout.addWidget(coder1)

        layout.addWidget(team_box)

        layout.addStretch()
        return tab
    
    def create_assemblies_tab(self):
        """
        Создает вкладку "Сборки"
        """
        tab = QWidget()
        layout = QVBoxLayout(tab)
        # Карточки сборок

        self.builds_list = QListWidget()
        self.builds_list.setStyleSheet("""
            QListWidget::item {
                background-color: #1c1e22;
                border-radius: 30px;
                padding: 12px;
                margin: 1px;
            }
            QListWidget::item:selected {
                background-color: #2a2e3a;
            }
        """)
        self.builds_list.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        layout.addWidget(self.builds_list)

        # Заглушка (пока нет сборок)
        self.no_builds_label = QLabel("Нет сохранённых сборок.\nНажмите 'Новая сборка'")
        self.no_builds_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.no_builds_label.setStyleSheet("color: #9aa0a6; padding: 30px;")
        layout.addWidget(self.no_builds_label)

        # Кнопка создания новой сборки
        new_btn = QPushButton("+ Новая сборка")
        new_btn.clicked.connect(self.create_new_build)
        layout.addWidget(new_btn)

        self.refresh_builds_list()
        return tab

    def create_new_build(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Новая сборка")
        dialog.setModal(True)
        dialog.setFixedSize(400, 250)
        QMessageBox.information(self, 'Без запуска', 'На этой вкладке доступно только создание сборок. К сожалению, логика запуска сборок пока не сделана и выпадает в ошибку.')
        layout = QVBoxLayout(dialog)
        
        #* Название сборки
        layout.addWidget(QLabel("Название сборки:"))
        name_input = QLineEdit()
        name_input.setPlaceholderText("Моя сборка")
        layout.addWidget(name_input)
        
        #* Модлоадер
        layout.addWidget(QLabel("Загрузчик:"))
        self.modloader_combo = QComboBox()
        self.modloader_combo.addItems(get_loaders())
        layout.addWidget(self.modloader_combo)

        #* Версия
        layout.addWidget(QLabel("Версия:"))
        self.version_list = QComboBox()
        layout.addWidget(self.version_list)
        
        #* Кнопки
        buttons = QHBoxLayout()
        save_btn = QPushButton("Создать")
        cancel_btn = QPushButton("Отмена")
        cancel_btn.clicked.connect(dialog.reject)
        buttons.addWidget(save_btn)
        buttons.addWidget(cancel_btn)
        layout.addLayout(buttons)
        
        def set_vers():
            modloader = self.modloader_combo.currentText()
            vers = get_support_ver(modloader, bool(self.settings.get('stable_only', True)))
            self.version_list.addItems(vers)

        def on_save():
            name = name_input.text().strip()
            if not name:
                QMessageBox.warning(dialog, "Ошибка", "Введите название сборки!")
                return
            
            version = self.version_list.currentText()
            modloader = self.modloader_combo.currentText()
            
            #? Создаём папку сборки
            #build_dir = self.create_build_folder(name, version, modloader)
            
            #? Сохраняем в настройки
            self.save_build(name, version, modloader)
            
            self.refresh_builds_list()
            dialog.accept()
        
        save_btn.clicked.connect(on_save)
        self.modloader_combo.activated.connect(set_vers)
        set_vers()
        dialog.exec()
    
    def edit_build(self, build_name):
        builds = self.settings.get("builds", {})
        build = builds.get(build_name)
        if not build:
            return

        dialog = QDialog(self)
        dialog.setWindowTitle(f"Редактирование: {build_name}")
        dialog.setModal(True)
        dialog.setFixedSize(400, 300)

        layout = QVBoxLayout(dialog)

        # Название
        layout.addWidget(QLabel("Название сборки:"))
        name_input = QLineEdit()
        name_input.setText(build_name)
        layout.addWidget(name_input)

        modloader = get_loaders()
        # Модлоадер
        layout.addWidget(QLabel("Модлоадер:"))
        modloader_combo = QComboBox()
        modloader_combo.addItems(modloader)
        modloader_combo.setCurrentText(build.get("modloader", "Forge"))
        layout.addWidget(modloader_combo)

        # Версия
        layout.addWidget(QLabel("Версия Minecraft:"))
        version_combo = QComboBox()
        layout.addWidget(version_combo)
        versions = get_support_ver(build.get("modloader", "Forge"), bool(self.settings.get('stable_only', True)))
        version_combo.addItems(versions)
        version_combo.setCurrentText(build.get("version"))

        # Кнопки
        buttons = QHBoxLayout()
        save_btn = QPushButton("Сохранить")
        cancel_btn = QPushButton("Отмена")
        cancel_btn.clicked.connect(dialog.reject)
        buttons.addWidget(save_btn)
        buttons.addWidget(cancel_btn)
        layout.addLayout(buttons)

        def on_save():
            new_name = name_input.text().strip()
            if not new_name:
                QMessageBox.warning(dialog, "Ошибка", "Введите название сборки!")
                return

            # Удаляем старую запись
            if new_name != build_name:
                del builds[build_name]

            # Сохраняем новую
            builds[new_name] = {
                "version": version_combo.currentText(),
                "modloader": modloader_combo.currentText()
            }
            self.settings.set("builds", builds)

            self.refresh_builds_list()
            dialog.accept()

        save_btn.clicked.connect(on_save)
        dialog.exec()

    def add_build_card(self, build_name, version, mods_count, modloader):
        # Виджет карточки
        card = QWidget()
        card_layout = QHBoxLayout(card)
        card_layout.setContentsMargins(10, 10, 10, 10)

        # Информация
        info = QVBoxLayout()
        name_label = QLabel(build_name)
        name_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        details = QLabel(f"Версия: {version}  |  Модов: {mods_count}  |  {modloader}")
        details.setStyleSheet("color: #9aa0a6; font-size: 12px;")
        info.addWidget(name_label)
        info.addWidget(details)

        # Кнопки
        buttons = QHBoxLayout()
        delete_btn = QPushButton("Удалить")
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: 1px solid #ff4d4d;
                color: #ff4d4d;
            }
            QPushButton:hover {
                background-color: #ff4d4d;
                color: white;
            }
        """)
        delete_btn.clicked.connect(lambda: self.delete_build(build_name))
        edit_btn = QPushButton("Настроить")
        edit_btn.clicked.connect(lambda: self.edit_build(build_name))
        play_btn = QPushButton("Играть")
        play_btn.clicked.connect(lambda: self.play_build(build_name))
        buttons.addWidget(delete_btn)
        buttons.addWidget(edit_btn)
        buttons.addWidget(play_btn)

        card_layout.addLayout(info)
        card_layout.addStretch()
        card_layout.addLayout(buttons)

        # Добавляем в список
        item = QListWidgetItem()
        card_height = 80
        card_weight = 80
        item.setSizeHint(QSize(card_weight, card_height))
        self.builds_list.addItem(item)
        self.builds_list.setItemWidget(item, card)

    def delete_build(self, build_name):
        reply = QMessageBox.question(
            self, 
            "Подтверждение", 
            f'Удалить сборку "{build_name}"?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            builds = self.settings.get("builds", {})
            if build_name in builds:
                del builds[build_name]
                self.settings.set("builds", builds)
                self.refresh_builds_list()

    def refresh_builds_list(self):
        self.builds_list.clear()
        builds = self.settings.get("builds", {})
        
        if not builds:
            self.no_builds_label.setVisible(True)
            return
        
        self.no_builds_label.setVisible(False)
        for name, data in builds.items():
            self.add_build_card(name, data["version"], 0, data["modloader"])

    def create_settings_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        title_view = QLabel("Лаунчер")
        title_view.setStyleSheet('qproperty-alignment: AlignCenter; font-weight: bold;')
        layout.addWidget(title_view)
        theme_layout = QHBoxLayout()
        theme_layout.addWidget(QLabel('Тема: '))
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Тёмная", "Светлая", "Синяя", "Красная", "Фиолетовая"])
        self.theme_combo.currentTextChanged.connect(self.change_theme)
        theme_layout.addWidget(self.theme_combo)
        layout.addLayout(theme_layout)

        lang_layout = QHBoxLayout()
        lang_layout.addWidget(QLabel('Язык интерфейса'))
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["Русский", "English"])
        self.lang_combo.currentTextChanged.connect(self.change_lang)
        lang_layout.addWidget(self.lang_combo)
        layout.addLayout(lang_layout)

        """corn_layout = QHBoxLayout()
        corn_layout.addWidget(QLabel('Использовать скругленные углы окна'))
        self.check_corners = QCheckBox()
        self.check_corners.setChecked(bool(self.settings.get('use_round_corners', False)))
        self.check_corners.stateChanged.connect(self.change_corners)
        corn_layout.addWidget(self.check_corners)
        layout.addLayout(corn_layout)"""

        api_layout = QHBoxLayout()
        api_layout.addWidget(QLabel('API загрузчика'))
        self.install_api = QComboBox()
        self.install_api.addItems(['Modrinth', 'CurseForge'])
        api_layout.addWidget(self.install_api)
        layout.addLayout(api_layout)

        stable_layout = QHBoxLayout()
        stable_layout.addWidget(QLabel('Использовать только стабильные версии'))
        self.stable_only = QCheckBox()
        self.stable_only.stateChanged.connect(self.on_stable_changed)
        stable_layout.addWidget(self.stable_only)
        layout.addLayout(stable_layout)

        auto_layout = QHBoxLayout()
        auto_layout.addWidget(QLabel('Автоматически обновлять лаунчер'))
        self.auto_update = QCheckBox()
        self.auto_update.setChecked(self.settings.get("auto_update", True))
        self.auto_update.stateChanged.connect(lambda: self.settings.set("auto_update", self.auto_update.isChecked()))
        auto_layout.addWidget(self.auto_update)
        layout.addLayout(auto_layout)


        title_jvm = QLabel('Настройки JAVA')
        title_jvm.setStyleSheet('qproperty-alignment: AlignCenter; font-weight: bold;')
        layout.addWidget(title_jvm)
        ram_layout = QHBoxLayout()
        ram_layout.addWidget(QLabel('Выделение RAM '))
        self.ram_input = QSpinBox()
        self.ram_input.setRange(1024, 20480)      # от 1 ГБ до 20 ГБ
        self.ram_input.setSingleStep(1024)        # шаг 1 ГБ
        self.ram_input.setSuffix(" MB")           # "1024 МБ"
        self.ram_input.setValue(4096)             # по умолчанию 4 ГБ
        self.ram_input.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.PlusMinus)
        self.ram_input.valueChanged.connect(self.on_ram_changed)
        ram_layout.addWidget(self.ram_input)
        layout.addLayout(ram_layout)
        args_layout = QHBoxLayout()
        args_layout.addWidget(QLabel('Аргументы JVM (только для опытных)'))
        self.jvm_args = QLineEdit()
        self.jvm_args.editingFinished.connect(self.args_save)
        args_layout.addWidget(self.jvm_args)
        layout.addLayout(args_layout)

        layout.addStretch()
        return tab

    def change_lang(self, lang):
        self.settings.set("lang", lang)
        QMessageBox.information(self, "Язык", "Перезапустите лаунчер для применения")
    
    def change_corners(self):
        self.settings.set('use_round_corners', bool(self.check_corners.isChecked()))
        QMessageBox.warning(self, 'Скругленные углы', 'Для применения состояние перезапустите лаунчер')

    def update_username(self):
        username = self.username_input.text()
        self.settings.set("username", username)
        self.username.setText(username)

    def load_settings(self):
        self.version_combo.setCurrentText(self.settings.get("last_version", "1.20.1"))
        self.username_input.setText(self.settings.get("username", ""))
        self.theme_combo.setCurrentText(self.settings.get("theme", "Тёмная"))
        self.ram_input.setValue(self.settings.get('ram', 4096))
        self.stable_only.setChecked(bool(self.settings.get('stable_only', True)))
        self.jvm_args.setText(self.settings.get('jvm_args', ''))

    def save_settings(self):
        self.settings.set("last_version", self.version_combo.currentText())
        self.settings.set("username", self.username_input.text())
        self.settings.set("theme", self.theme_combo.currentText())

    def change_theme(self, theme):
        self.save_settings()
        self.setStyleSheet(get_style(theme))

    def launch(self):
        username = self.username_input.text() #? Получаем ник
        version = self.version_combo.currentText() #? Получаем версию
        if not username:
            QMessageBox.warning(self, "Ошибка", "Введите имя аккаунта!")
            return
        
        if not version:
            QMessageBox.warning(self, "Ошибка", "Выберите версию!")
            return
        
        #? Проверяем, установлена ли версия
        if not os.path.exists(f"{const.MC_DIR}\\versions\\{version}\\{version}.jar"):
            QMessageBox.warning(self, "Ошибка", "Версия не установлена!")
            self.check_setup()
            return

        self.start_state.setText('Запуск...')
        self.start_time = time.time()
        QApplication.processEvents()
        state, info, process = launch_minecraft(version=version, username=username, ram=self.ram_input.value())
        if state == False:
            QMessageBox.warning(self, "Ошибка", f"{info}")
            return
        self.process = process
        # Запускаем поток для ожидания завершения
        self.monitor_thread = MonitorThread(process.pid)
        self.monitor_thread.finished.connect(self.on_game_closed)
        self.monitor_thread.start()
        self.start_state.setText('Запущено')
        self.play_btn.setEnabled(False)
        self.play_btn.setText("Игра уже запущена")
        self.kill_btn.setVisible(True)
        QApplication.processEvents()

    def kill_game(self):
        reply = QMessageBox.question(
            self, 
            "Подтверждение", 
            f'Вы уверены, что хотите закрыть игру? В таком случае данные могут не сохраниться.',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            if self.process:
                self.process.terminate()
                self.process = None
                self.play_btn.setEnabled(True)
                self.play_btn.setText("Играть")
                self.kill_btn.setVisible(False)

    def on_game_closed(self):
        self.kill_btn.setVisible(False)
        self.play_btn.setEnabled(True)
        self.play_btn.setText("Играть")
        self.start_state.setText('✓ Все готово к запуску')
        session_seconds = int(time.time() - self.start_time)
        total_seconds = self.settings.get("total_playtime", 0) + session_seconds
        self.settings.set("total_playtime", total_seconds)
        self.update_playtime_display()

    def update_playtime_display(self):
        total_seconds = self.settings.get("total_playtime", 0)
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        self.playout_label.setText(f"Наиграно: {hours} ч {minutes} мин")

    def on_ram_changed(self, value):
        self.settings.set("ram", value)
    
    def on_stable_changed(self):
        self.settings.set('stable_only', bool(self.stable_only.isChecked()))
    
    def args_save(self):
        self.settings.set('jvm_args', self.jvm_args.text())

    def set_rounded_corners(self, radius=20):
        from PyQt6.QtGui import QPainterPath, QRegion
        from PyQt6.QtCore import QRectF
        path = QPainterPath()
        rect = QRectF(self.rect())
        path.addRoundedRect(rect, radius, radius)
        region = QRegion(path.toFillPolygon().toPolygon())
        self.setMask(region)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.is_on_title_bar(event.pos()):
            self.drag_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and hasattr(self, 'drag_pos'):
            self.move(self.pos() + event.globalPosition().toPoint() - self.drag_pos)
            self.drag_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event):
        if hasattr(self, 'drag_pos'):
            del self.drag_pos

    def is_on_title_bar(self, pos):
        return pos.y() <= 40  # высота заголовка

    def check_setup(self):
        version = self.version_combo.currentText()
        # Проверяем, установлена ли версия
        if not os.path.exists(f"{const.MC_DIR}\\versions\\{version}\\{version}.jar"):
            self.start_state.setText('✗ требуется установка')
            self.play_btn.setText('Установить')
            try:
                self.play_btn.clicked.disconnect()
            except TypeError:
                pass
            self.play_btn.clicked.connect(self.install_ver)
        else:
            self.start_state.setText('✓ Все готово к запуску')
            self.play_btn.setText('Играть')
            try:
                self.play_btn.clicked.disconnect()
            except TypeError:
                pass
            self.play_btn.clicked.connect(self.launch)

    def update_callback(self, progress, total, status):
        percent = int(progress / total * 100) if total > 0 else 0
        self.install_progressbar.setValue(percent)
        self.start_state.setText(status)
        QApplication.processEvents()  # чтобы UI не завис

    def closeEvent(self, event):
        self.save_settings()
        logger.info('Exiting...')
        event.accept()

    def restart(self):
        self.save_settings()
        import sys
        import subprocess
        import os
        main_path = os.path.join(os.path.dirname(__file__), "..", "main.py")
        subprocess.Popen([sys.executable, main_path])
        logger.info('Restarting...')
        QApplication.instance().quit()

    def install_ver(self, type='install_ver'):
        if self.install_thread and self.install_thread.isRunning():
            QMessageBox.warning(self, "Ошибка", "Установка уже идёт!")
            return
        version = self.version_combo.currentText()
        
        self.install_progressbar.show()
        self.install_progressbar.setValue(0)
        self.play_btn.setEnabled(False)
        logger.info('trying to start install thread...')
        self.install_thread = InstallThread(version=version, mc_dir=const.MC_DIR, type='install_ver')
        self.install_thread.progress.connect(self.update_progress)
        self.install_thread.status.connect(self.start_state.setText)
        self.install_thread.total.connect(self.set_total)
        self.install_thread.finished.connect(self.install_finished)
        self.install_thread.start()
        QApplication.processEvents()

    def update_progress(self, percent):
        self.install_progressbar.setValue(percent)

    def set_total(self, total):
        self.install_progressbar.setRange(0, total)

    def play_build(self, build_name):
        builds = self.settings.get("builds", {})
        build = builds.get(build_name)
        if not build:
            return
        
        version = build["version"]
        self.modloader = build["modloader"]
        build_dir = build["path"]
        print(f'{const.MC_DIR}\\versions\\{version}\\{version}.jar')
        if not os.path.exists(f'{const.MC_DIR}\\versions\\{version}\\{version}.jar'):
            self.install_mod(version, self.modloader, build_name)
            return

        launch_build(ram=self.ram_input.value(), build_dir=build_dir, version=version, username=self.username_input.text())
        """# Запускаем с указанием папки сборки как gameDir
        cmd = [
            "java", f"-Xmx{self.ram_input.value()}M",
            f"-Djava.library.path={build_dir}\\natives",
            "-cp", f"{build_dir}/{version}.jar",
            "net.minecraft.client.main.Main",
            "--username", self.username_input.text(),
            "--version", version,
            "--gameDir", build_dir,
            "--assetsDir", "./minecraft/assets"
        ]
        
        subprocess.Popen(cmd)"""

    def install_mod(self, version, modloader, build_name):
        self.current_build_name = build_name
        self.expected_version = version
        self.install_progressbar.setVisible(True)
        self.install_progressbar.setValue(0)
            
        self.install_thread = InstallThread(version, const.MC_DIR, 'install_mod', modloader)
        self.install_thread.progress.connect(self.update_progress)
        self.install_thread.status.connect(self.start_state.setText)
        self.install_thread.total.connect(self.set_total)
        self.install_thread.finished.connect(self.on_install_finished)
        self.install_thread.start()

    def save_build(self, build_name, version, modloader):
        builds = self.settings.get("builds", {})
        builds[build_name] = {
            "version": version,
            "modloader": modloader,
            "path": f".\\minecraft\\versions\\{build_name}"
        }
        self.settings.set("builds", builds)

    def create_build_folder(self, build_name, version, modloader):
        builds_dir = f".\\minecraft\\versions\\{build_name}"
        os.makedirs(builds_dir, exist_ok=True)
        
        # Создаём version.json
        version_data = {
            "name": build_name,
            "version": version,
            "modloader": modloader,
            "mods": []
        }
        
        with open(f"{builds_dir}\\version.json", "w") as f:
            json.dump(version_data, f, indent=4)
        
        # Создаём папки
        os.makedirs(f"{builds_dir}\\mods", exist_ok=True)
        os.makedirs(f"{builds_dir}\\config", exist_ok=True)
        
        return builds_dir

    def install_finished(self, success, message, name=None):
        self.install_thread.wait()
        self.install_thread.deleteLater()  # безопасно удаляем
        self.install_thread = None
        self.install_progressbar.hide()
        self.play_btn.setEnabled(True)
        
        if success:
            self.start_state.setText("✓ Установка завершена")
            self.check_setup()
            logger.info('Installation finished: no error reported')
        else:
            self.start_state.setText(f"✗ Ошибка установки")
            QMessageBox.warning(self, "Ошибка", message)
            logger.info('Installation finished: error: ', message)

    def create_new_account(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Новый аккаунт")
        dialog.setModal(True)
        dialog.setFixedWidth(400)

        layout = QVBoxLayout(dialog)

        #* Тип аккаунта
        layout.addWidget(QLabel("Тип аккаунта"))
        account_type = QComboBox()
        account_type.addItems(['OFFLINE'])
        layout.addWidget(account_type)

        #* Никнейм
        layout.addWidget(QLabel("Никнейм"))
        username = QLineEdit()
        username.setPlaceholderText("Никнейм")
        layout.addWidget(username)
        
        #* Кнопки
        buttons = QHBoxLayout()
        create_btn = QPushButton("Создать")
        cancel_btn = QPushButton("Отмена")
        cancel_btn.clicked.connect(dialog.reject)
        buttons.addWidget(create_btn)
        buttons.addWidget(cancel_btn)
        layout.addLayout(buttons)

        def creating_account():
            msg, state = self.accounts.create_account(nickname=username.text(), type=account_type.currentText())
            print(state)
            if state:
                self.update_account_info()
                dialog.accept()
            else:
                QMessageBox.warning(self, "Ошибка", msg)

        create_btn.clicked.connect(creating_account)
        dialog.exec()

    def update_account_info(self):
        username = self.change_account.currentText()
        account_info = self.accounts.get_account_info(username)

        self.username_input.setText(username)
        self.account_type.setText(account_info['type'])
        self.uuid_input.setText(account_info['uuid'])

    def on_install_finished(self, success, message, installed_version):
        self.install_thread.wait()
        self.install_thread.deleteLater()
        self.install_thread = None
        self.install_progressbar.setVisible(False)
        self.play_btn.setEnabled(True)

        if not success:
            self.start_state.setText(f"✗ Ошибка установки")
            logger.error(message)
            return
        self.start_state.setText("✓ Установка завершена")
        
        # installed_version — то, что вернула библиотека (например, "1.20.1-forge-47.3.0")
        original_dir = f".\\minecraft\\versions\\{installed_version}"
        new_dir = f".\\minecraft\\versions\\{self.current_build_name}"
        
        # Сохраняем в настройки
        self.save_build(self.current_build_name, installed_version, self.modloader)