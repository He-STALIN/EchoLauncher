from src.settings import SettingsManager
#from src.utils import logger
import uuid

class AccountManager():
    """
    Класс управления аккаунтами
    """
    def __init__(self):
        super().__init__()
        self.settings = SettingsManager()

    def create_account(self, nickname, type = 'OFFLINE'):
        """
        Создание игрового аккаунта
        """
        try:
            accounts = self.settings.get('accounts') #? получаем список аккаунтов
            temp = accounts.get(nickname, None)
            if temp:
                return "account has already exist", 0


            dns = uuid.NAMESPACE_DNS
            UUID = uuid.uuid5(dns, nickname)

            account = {
                'uuid': str(UUID),
                'type': type
            }
            accounts[nickname] = account

            self.settings.set('accounts', accounts)
            return '', 1
        except Exception as e:
            #logger.error(f'account creation error: {e}')
            return f'error: {e}', 0

    def get_uuid(self, nickname):
        try:
            accounts = self.settings.get('accounts')

            account = accounts.get(nickname)

            if account:
                return account.get('uuid')
        except Exception as e:
            #logger.error(f'error getting uuid: {e}')
            return f'error: {e}'
        
    def get_accounts(self):
        try:
            accounts = self.settings.get('accounts')

            awer = accounts.keys()
            return awer
        except Exception as e:
            #logger.error(f'error: {e}')
            return []
        
    def get_account_info(self, nickname):
        try:
            accounts = self.settings.get('accounts')
            account = accounts.get(nickname)
            if account:
                return account
            else:
                return {}
        except Exception as e:
            #logger.error(f"account parsing error: {e}")
            return {}