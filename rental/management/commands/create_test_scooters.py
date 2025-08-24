"""
Django management команда для создания тестовых записей скутеров
"""
from django.core.management.base import BaseCommand
from rental.models import ScooterRentalRecord
from decimal import Decimal
from django.utils import timezone


class Command(BaseCommand):
    help = 'Создает тестовые записи скутеров для демонстрации AJAX редактирования'

    def handle(self, *args, **options):
        self.stdout.write('🏍️ Создание тестовых записей скутеров...')

        # Тестовые данные
        test_scooters = [
            {
                'power': '125cc',
                'model': 'Honda PCX 125',
                'year': 2023,
                'customer_name': 'Иван Петров',
                'sticker': 'PCX001',
                'customer_number': '+66123456789',
                'old_scooter_number': 'PCX001',
                'engine_oil_km': 5000,
                'gear_oil': 'Замена через 1000км',
                'radiator_water': 'Норма',
                'front_brakes_km': 8000,
                'rear_brakes_km': 8000,
                'air_filter_km': 3000,
                'spark_plugs_km': 10000,
                'cigarette_lighter': True,
                'front_bearing': 'Хорошее',
                'rear_bearing': 'Хорошее',
                'front_tire': 'Новая',
                'rear_tire': 'Новая',
                'battery': 'Хорошая',
                'belt': 'Норма',
                'starter': 'Работает',
                'sinotrack_gps': 'GPS001',
                'color': 'Белый',
                'base_price': Decimal('800.00'),
                'days_1_3': Decimal('1000.00'),
                'days_4_7': Decimal('900.00'),
                'days_7_14': Decimal('800.00'),
                'days_15_25': Decimal('700.00'),
                'december_price': Decimal('1200.00'),
                'january_price': Decimal('1200.00'),
                'summer_price': Decimal('600.00'),
            },
            {
                'power': '150cc',
                'model': 'Honda PCX 150',
                'year': 2022,
                'customer_name': 'Мария Сидорова',
                'sticker': 'PCX002',
                'customer_number': '+66987654321',
                'old_scooter_number': 'PCX002',
                'engine_oil_km': 3000,
                'gear_oil': 'Свежее',
                'radiator_water': 'Норма',
                'front_brakes_km': 5000,
                'rear_brakes_km': 5000,
                'air_filter_km': 2000,
                'spark_plugs_km': 8000,
                'cigarette_lighter': False,
                'front_bearing': 'Хорошее',
                'rear_bearing': 'Требует внимания',
                'front_tire': 'Хорошая',
                'rear_tire': 'Средняя',
                'battery': 'Отличная',
                'belt': 'Норма',
                'starter': 'Работает',
                'sinotrack_gps': 'GPS002',
                'rear_disc_needs_replacement': 'Задний диск надо менять. чтоб задний тормоз не скрипел. но вроде не скрипит',
                'color': 'Черный',
                'base_price': Decimal('900.00'),
                'days_1_3': Decimal('1100.00'),
                'days_4_7': Decimal('1000.00'),
                'days_7_14': Decimal('900.00'),
                'days_15_25': Decimal('800.00'),
                'december_price': Decimal('1300.00'),
                'january_price': Decimal('1300.00'),
                'summer_price': Decimal('700.00'),
            },
            {
                'power': '300cc',
                'model': 'Yamaha NMAX 300',
                'year': 2024,
                'customer_name': '',
                'sticker': 'NMAX001',
                'customer_number': '',
                'old_scooter_number': 'NMAX001',
                'engine_oil_km': 1000,
                'gear_oil': 'Новое',
                'radiator_water': 'Полный',
                'front_brakes_km': 1000,
                'rear_brakes_km': 1000,
                'air_filter_km': 500,
                'spark_plugs_km': 1000,
                'cigarette_lighter': True,
                'front_bearing': 'Новое',
                'rear_bearing': 'Новое',
                'front_tire': 'Новая',
                'rear_tire': 'Новая',
                'battery': 'Новая',
                'belt': 'Новый',
                'starter': 'Отлично',
                'sinotrack_gps': 'GPS003',
                'color': 'Красный',
                'base_price': Decimal('1200.00'),
                'days_1_3': Decimal('1500.00'),
                'days_4_7': Decimal('1400.00'),
                'days_7_14': Decimal('1300.00'),
                'days_15_25': Decimal('1200.00'),
                'december_price': Decimal('1800.00'),
                'january_price': Decimal('1800.00'),
                'summer_price': Decimal('1000.00'),
            }
        ]

        created_count = 0
        for scooter_data in test_scooters:
            # Проверяем, не существует ли уже запись с таким номером
            if not ScooterRentalRecord.objects.filter(
                old_scooter_number=scooter_data['old_scooter_number']
            ).exists():
                ScooterRentalRecord.objects.create(**scooter_data)
                created_count += 1
                self.stdout.write(f"✅ Создан скутер: {scooter_data['model']} ({scooter_data['old_scooter_number']})")
            else:
                self.stdout.write(f"⚠️ Скутер {scooter_data['old_scooter_number']} уже существует")

        self.stdout.write(
            self.style.SUCCESS(f'✅ Создано {created_count} новых записей скутеров')
        )
        
        total_records = ScooterRentalRecord.objects.count()
        self.stdout.write(f"📊 Всего записей в базе: {total_records}")
        
        self.stdout.write(
            self.style.SUCCESS('\n🎉 Тестовые данные готовы! Откройте http://127.0.0.1:8000/scooters/ для AJAX редактирования')
        )
