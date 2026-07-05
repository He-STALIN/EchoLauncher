from src.utils import logger, get_launch_command
from PyQt6.QtCore import QThread, pyqtSignal
import minecraft_launcher_lib as mll
from src.const import const
import subprocess
import json
import psutil
import time
import os

def launch_minecraft(version, username, ram=4096):
    try:
        ver_dir = f"{const.MC_DIR}\\versions\\{version}"
        jar = f"{ver_dir}\\{version}.jar"
        
        if not os.path.exists(jar):
            return False, "Версия не установлена"
        
        # Получаем команду
        cmd = get_launch_command(version, username, const.MC_DIR, ram)
        
        # Запускаем
        logger.info('starting Minecraft...')
        process = subprocess.Popen(cmd, cwd=const.MC_DIR, creationflags=subprocess.CREATE_NO_WINDOW)
        return True, "Запущено", process
    except Exception as e:
        logger.error(f'err in launching MC: {e}')
        return False, e, 0

def launch_build(ram, build_dir, version, username):
    with open(f'{const.MC_DIR}\\versions\\{version}\\{version}.json', 'r', encoding='utf-8') as f:
        version_info = json.load(f)
    libs = mll.command.get_libraries(version_info, const.MC_DIR)
    cmd = [
        "java", f"-Djava.library.path={build_dir}\\natives",
        f"-Xmx{ram}M", "-cp", f"{build_dir}\\{version}.jar; {libs}",
        "net.minecraft.client.main.Main",
        "--username", username,
        "--version", version,
        "--gameDir", build_dir,
        "--assetsDir", "./minecraft/assets"
    ]
    print(cmd)
        
    subprocess.Popen(cmd)

def get_loaders():
    loaders = mll.mod_loader.list_mod_loader()
    return loaders

def get_support_ver(modloader, stable_only=True):
    loader = mll.mod_loader.get_mod_loader(modloader)
    vers = loader.get_minecraft_versions(stable_only=stable_only)
    return vers

def get_versions():
    try:
        logger.info('Get versions...')
        raw_versions = mll.utils.get_available_versions(const.MC_DIR)
        versions = []
        for v in raw_versions:
            versions.append(v['id'])
        logger.info(f'{len(versions)} versions have been received')
        return versions
    except Exception as e:
        logger.error('Error get versions: ', e)

def install_loader(version, loader, path, callback=None):
    modloader = mll.mod_loader.get_mod_loader(loader)
    try:
        modloader.install(version, minecraft_directory=path, callback=callback)
        return True
    except Exception as e:
        logger.error('Error installing loader: ', e)

class InstallThread(QThread):
    progress = pyqtSignal(int)
    status = pyqtSignal(str)
    total = pyqtSignal(int)
    finished = pyqtSignal(bool, str, str)

    def __init__(self, version, mc_dir, type='install_ver', modloader=None):
        super().__init__()
        self.version = version
        self.mc_dir = mc_dir
        self.type = str(type)
        self.modloader = modloader

    def run(self):
        def set_progress(progress):
            self.progress.emit(progress)

        def set_status(status):
            self.status.emit(status)
        
        def set_max(total):
            self.total.emit(total)

        callback = {
            "setProgress": set_progress,
            "setStatus": set_status,
            "setMax": set_max
        }
        name = self.version
        try:
            logger.info(f'Trying installing {self.version}...')
            if self.type == 'install_ver':
                mll.install.install_minecraft_version(self.version, self.mc_dir, callback=callback)
            elif self.type == 'install_mod':
                modloader = mll.mod_loader.get_mod_loader(self.modloader)
                name = modloader.install(self.version, self.mc_dir, callback=callback)
            self.finished.emit(True, "Установка завершена", name)
        except Exception as e:
            self.finished.emit(False, str(e), name)

class MonitorThread(QThread):
    finished = pyqtSignal(int)  # время в секундах

    def __init__(self, pid):
        super().__init__()
        self.pid = pid

    def run(self):
        try:
            process = psutil.Process(self.pid)
            while process.is_running():
                time.sleep(5)  # проверяем каждые 5 секунд
        except:
            pass
        finally:
            self.finished.emit(1)  # сигнал о завершении