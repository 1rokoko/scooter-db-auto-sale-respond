"""
Django management команда для тестирования системы
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from rental.models import Customer, Scooter, Rental, PricingTier, ChatHistory
from rental.utils import test_deepseek_connection, process_incoming_message
from decimal import Decimal


class Command(BaseCommand):
    help = 'Тестирует основные функции системы аренды мотоциклов'

    def add_arguments(self, parser):
        parser.add_argument(
            '--create-test-data',
            action='store_true',
            help='Создать тестовые данные',
        )
        parser.add_argument(
            '--test-deepseek',
            action='store_true',
            help='Тестировать DeepSeek API',
        )
        parser.add_argument(
            '--test-chat',
            action='store_true',
            help='Тестировать чат-бот',
        )

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('🚀 Запуск тестирования системы аренды мотоциклов')
        )

        if options['create_test_data']:
            self.create_test_data()

        if options['test_deepseek']:
            self.test_deepseek_api()

        if options['test_chat']:
            self.test_chatbot()

        if not any([options['create_test_data'], options['test_deepseek'], options['test_chat']]):
            self.run_all_tests()

    def create_test_data(self):
        """Создает тестовые данные"""
        self.stdout.write('📊 Создание тестовых данных...')

        # Создаем тестового клиента
        customer, created = Customer.objects.get_or_create(
            phone_number='+66123456789',
            defaults={
                'name': 'Тестовый Клиент',
                'telegram_id': 123456789,
                'telegram_username': 'test_user'
            }
        )
        if created:
            self.stdout.write(f'✅ Создан клиент: {customer.name}')

        # Создаем тестовый скутер
        scooter, created = Scooter.objects.get_or_create(
            old_scooter_number='TEST001',
            defaults={
                'model': 'Honda PCX 150',
                'power': '150cc',
                'year': 2023,
                'color': 'Белый',
                'is_available': True
            }
        )
        if created:
            self.stdout.write(f'✅ Создан скутер: {scooter.model}')

        # Создаем тестовый тариф
        pricing, created = PricingTier.objects.get_or_create(
            scooter=scooter,
            defaults={
                'base_price': Decimal('800.00'),
                'days_1_3': Decimal('1000.00'),
                'days_4_7': Decimal('900.00'),
                'days_7_14': Decimal('800.00'),
                'days_15_25': Decimal('700.00')
            }
        )
        if created:
            self.stdout.write(f'✅ Создан тариф для {scooter.model}')

        # Создаем тестовую аренду
        rental, created = Rental.objects.get_or_create(
            customer=customer,
            scooter=scooter,
            status='active',
            defaults={
                'start_date': timezone.now(),
                'end_date': timezone.now() + timezone.timedelta(days=7),
                'daily_rate': Decimal('800.00'),
                'deposit': Decimal('5000.00')
            }
        )
        if created:
            self.stdout.write(f'✅ Создана аренда: {customer.name} - {scooter.model}')

        self.stdout.write(self.style.SUCCESS('✅ Тестовые данные созданы'))

    def test_deepseek_api(self):
        """Тестирует DeepSeek API"""
        self.stdout.write('🤖 Тестирование DeepSeek API...')

        result = test_deepseek_connection()
        
        if result['status'] == 'success':
            self.stdout.write(self.style.SUCCESS(f"✅ {result['message']}"))
            self.stdout.write(f"Пример ответа: {result['response_preview']}")
        else:
            self.stdout.write(self.style.ERROR(f"❌ {result['message']}"))

    def test_chatbot(self):
        """Тестирует чат-бота"""
        self.stdout.write('💬 Тестирование чат-бота...')

        try:
            # Создаем или получаем тестового клиента
            customer = Customer.objects.filter(telegram_id=123456789).first()
            if not customer:
                self.stdout.write(self.style.WARNING('⚠️ Тестовый клиент не найден. Создайте тестовые данные сначала.'))
                return

            # Тестовые сообщения
            test_messages = [
                "Привет! Расскажи о ваших мотоциклах",
                "Какие у вас цены на аренду?",
                "Можно ли арендовать на неделю?"
            ]

            for message in test_messages:
                self.stdout.write(f"👤 Клиент: {message}")
                
                try:
                    response = process_incoming_message(
                        customer_identifier=str(customer.telegram_id),
                        message_text=message,
                        platform='telegram',
                        identifier_type='telegram_id'
                    )
                    self.stdout.write(f"🤖 Бот: {response[:100]}...")
                    
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f"❌ Ошибка: {e}"))

            self.stdout.write(self.style.SUCCESS('✅ Тестирование чат-бота завершено'))

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ Ошибка тестирования чат-бота: {e}"))

    def run_all_tests(self):
        """Запускает все тесты"""
        self.stdout.write('🔄 Запуск всех тестов...')
        
        self.create_test_data()
        self.test_deepseek_api()
        self.test_chatbot()
        
        # Статистика
        self.stdout.write('\n📈 Статистика системы:')
        self.stdout.write(f"Клиентов: {Customer.objects.count()}")
        self.stdout.write(f"Скутеров: {Scooter.objects.count()}")
        self.stdout.write(f"Активных аренд: {Rental.objects.filter(status='active').count()}")
        self.stdout.write(f"Сообщений в истории: {ChatHistory.objects.count()}")
        
        self.stdout.write(self.style.SUCCESS('\n🎉 Все тесты завершены!'))
