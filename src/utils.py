import os
import logging
from minecraft_launcher_lib import command
from .const import const
from .auth.accountManager import AccountManager
import logging
from logging.handlers import RotatingFileHandler

accountManager = AccountManager()

def get_launch_command(version, username, mc_dir, ram=4096):
    """
    Создает команду для запуска версии
    Args:
        version: запускаемая версия
        username: никнейм пользователя
        mc_dir: директория майнкрафта
        ram: максимальное выделение ОЗУ
    Returns:
        cmd: команда для запуска

    """

    options = {
        "username": username,
        "uuid": accountManager.get_uuid(username),
        "token": "0",
        "jvmArguments": [f'-Xmx{ram}M'],
        "launcherName": "EchoLauncher",
        "launcherVersion": str(const.LAUNCHER_VER)
    }
    
    cmd = command.get_minecraft_command(version, mc_dir, options)
    return cmd


def get_logger(name):
    """Возвращает настроенный логгер для модуля"""
    logger = logging.getLogger(name)
    
    if not logger.handlers:  # чтобы не дублировать
        logger.setLevel(logging.INFO)
        
        formatter = logging.Formatter(
            '[%(asctime)s] %(levelname)s in %(name)s: %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Консоль
        console = logging.StreamHandler()
        console.setFormatter(formatter)
        logger.addHandler(console)
        
        # Файл
        os.makedirs('logs', exist_ok=True)
        file_handler = RotatingFileHandler(
            f'logs/{name}.log', maxBytes=3*1024*1024, backupCount=3, encoding='utf-8'
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger

logger = get_logger('echolauncher')