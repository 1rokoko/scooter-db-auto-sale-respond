from django.apps import AppConfig


class RentalConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'rental'
    verbose_name = 'Система аренды мотоциклов'

    def ready(self):
        """Инициализация приложения"""
        # Импорт сигналов, если они будут добавлены
        pass
