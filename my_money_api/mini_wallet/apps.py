from django.apps import AppConfig


class MiniWalletConfig(AppConfig):
    name = 'mini_wallet'

    def ready(self):
        import mini_wallet.signals