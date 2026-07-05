from PyQt6.QtCore import QSettings

class SettingsManager:
    def __init__(self, company="Monad Labs", app="EchoLauncher"):
        self.settings = QSettings(company, app)

    def get(self, key, default=None):
        return self.settings.value(key, default)

    def set(self, key, value):
        self.settings.setValue(key, value)