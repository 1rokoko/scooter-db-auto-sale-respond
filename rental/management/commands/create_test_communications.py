"""
Django management команда для создания тестовых данных CustomerCommunications
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from rental.models import CustomerCommunications, Customer
from datetime import timedelta
import random


class Command(BaseCommand):
    help = 'Создает тестовые данные для таблицы CustomerCommunications'

    def handle(self, *args, **options):
        self.stdout.write('🔄 Создание тестовых данных для CustomerCommunications...')
        
        # Очищаем существующие данные
        CustomerCommunications.objects.all().delete()
        self.stdout.write('🗑️ Очищены существующие данные')
        
        # Создаем тестовые данные
        test_data = [
            {
                'name': 'Алексей Петров',
                'phone_number': '+66812345678',
                'telegram_username': '@alex_petrov',
                'is_client': True,
                'communication_platform': 'telegram',
                'chat_history': '''[2025-08-20 10:30:00] customer: Привет! Хочу арендовать скутер на завтра
[2025-08-20 10:32:15] assistant: Здравствуйте! Конечно, поможем с арендой. На какой срок планируете?
[2025-08-20 10:33:00] customer: На 3 дня. Что-то мощное для поездок по горам
[2025-08-20 10:35:20] assistant: Рекомендую Honda PCX 150cc или Yamaha NMAX 155cc. Оба отлично подходят для горных дорог
[2025-08-20 10:36:45] customer: Какая цена за Honda PCX на 3 дня?
[2025-08-20 10:38:10] assistant: Honda PCX 150cc - 800 бат в день, за 3 дня будет 2400 бат + залог 5000 бат''',
                'notes': 'Постоянный клиент, предпочитает мощные скутеры'
            },
            {
                'name': 'Мария Иванова',
                'phone_number': '+66823456789',
                'telegram_username': '@maria_iv',
                'is_client': True,
                'communication_platform': 'telegram',
                'chat_history': '''[2025-08-21 14:15:00] customer: Добрый день! Можно ли арендовать скутер для новичка?
[2025-08-21 14:16:30] assistant: Конечно! Для новичков рекомендуем Honda Click 125cc или Yamaha Mio 115cc
[2025-08-21 14:17:45] customer: А есть ли обучение вождению?
[2025-08-21 14:19:00] assistant: Да, предоставляем базовое обучение бесплатно при аренде на 2+ дня
[2025-08-21 14:20:15] customer: Отлично! Хочу Honda Click на неделю
[2025-08-21 14:22:00] assistant: Honda Click 125cc на неделю - 4900 бат (700 бат/день). Включено обучение и шлем''',
                'notes': 'Новичок, нужно обучение'
            },
            {
                'name': 'Дмитрий Козлов',
                'phone_number': '+66834567890',
                'telegram_username': '@dmitry_k',
                'is_client': False,
                'communication_platform': 'whatsapp',
                'chat_history': '''[2025-08-22 09:00:00] customer: Hello, do you have scooters for rent?
[2025-08-22 09:02:00] assistant: Yes! We have various scooters available. What type are you looking for?
[2025-08-22 09:03:30] customer: Something for city riding, automatic transmission
[2025-08-22 09:05:00] assistant: Perfect! Honda Click 125cc or Yamaha Mio 115cc are great for city. Both automatic
[2025-08-22 09:06:15] customer: What's the price for Honda Click for 5 days?
[2025-08-22 09:08:00] assistant: Honda Click 125cc for 5 days - 3250 baht (650 baht/day). Includes helmet and insurance''',
                'notes': 'Англоговорящий клиент, интересуется городскими поездками'
            },
            {
                'name': 'Анна Смирнова',
                'phone_number': '+66845678901',
                'telegram_username': '@anna_smirnova',
                'is_client': True,
                'communication_platform': 'telegram',
                'chat_history': '''[2025-08-23 16:30:00] customer: Привет! Мой скутер сломался, нужна замена срочно
[2025-08-23 16:31:15] assistant: Здравствуйте! Что случилось с вашим скутером?
[2025-08-23 16:32:00] customer: Не заводится, наверное аккумулятор сел
[2025-08-23 16:33:30] assistant: Понятно. Можем заменить на аналогичный Honda PCX. Где вы находитесь?
[2025-08-23 16:34:45] customer: Возле Биг Будды. Как быстро можете подъехать?
[2025-08-23 16:36:00] assistant: Выезжаем к вам, будем через 30 минут. Привезем замену и заберем сломанный''',
                'notes': 'Постоянный клиент, нужна техподдержка'
            },
            {
                'name': 'Игорь Волков',
                'phone_number': '+66856789012',
                'telegram_username': '@igor_wolf',
                'is_client': False,
                'communication_platform': 'telegram',
                'chat_history': '''[2025-08-23 11:00:00] customer: Сколько стоит аренда на месяц?
[2025-08-23 11:02:00] assistant: Месячная аренда от 12000 бат за Honda Click до 18000 за Honda PCX
[2025-08-23 11:03:15] customer: А есть ли скидки для долгосрочной аренды?
[2025-08-23 11:05:00] assistant: Да! При аренде на месяц скидка 15%, на 2 месяца - 20%
[2025-08-23 11:06:30] customer: Интересно. Можно посмотреть скутеры завтра?
[2025-08-23 11:08:00] assistant: Конечно! Приезжайте в офис с 9:00 до 18:00. Адрес: Патонг, ул. Бангла''',
                'notes': 'Интересуется долгосрочной арендой'
            },
            {
                'name': 'Елена Попова',
                'phone_number': '+66867890123',
                'telegram_username': '@elena_popova',
                'is_client': True,
                'communication_platform': 'telegram',
                'chat_history': '''[2025-08-22 20:00:00] customer: Добрый вечер! Завтра улетаю, нужно вернуть скутер
[2025-08-22 20:01:30] assistant: Добрый вечер! Во сколько ваш рейс? Организуем возврат
[2025-08-22 20:02:15] customer: Рейс в 14:30, хотелось бы вернуть до 11:00
[2025-08-22 20:03:45] assistant: Отлично! Можете привезти к нам в офис до 11:00 или заберем у вас в отеле
[2025-08-22 20:04:30] customer: Лучше заберите в отеле. Hilton Arcadia, номер 512
[2025-08-22 20:06:00] assistant: Записал! Приедем завтра в 10:30. Подготовьте документы и ключи''',
                'notes': 'Возврат скутера, вылет завтра'
            }
        ]
        
        # Получаем существующих клиентов для связи
        existing_customers = list(Customer.objects.all())
        
        created_count = 0
        for data in test_data:
            # Случайно связываем с существующими клиентами
            related_customer = random.choice(existing_customers) if existing_customers and random.choice([True, False]) else None
            
            # Создаем запись
            comm = CustomerCommunications.objects.create(
                name=data['name'],
                phone_number=data['phone_number'],
                telegram_username=data['telegram_username'],
                is_client=data['is_client'],
                communication_platform=data['communication_platform'],
                chat_history=data['chat_history'],
                notes=data['notes'],
                related_customer=related_customer,
                first_contact_date=timezone.now() - timedelta(days=random.randint(1, 30)),
                last_contact_date=timezone.now() - timedelta(hours=random.randint(1, 48))
            )
            created_count += 1
            self.stdout.write(f'✅ Создан: {comm.name} ({comm.phone_number})')
        
        self.stdout.write(
            self.style.SUCCESS(f'🎉 Успешно создано {created_count} записей CustomerCommunications')
        )
        
        # Статистика
        total_communications = CustomerCommunications.objects.count()
        clients_count = CustomerCommunications.objects.filter(is_client=True).count()
        
        self.stdout.write(f'📊 Статистика:')
        self.stdout.write(f'   Всего записей: {total_communications}')
        self.stdout.write(f'   Активных клиентов: {clients_count}')
        self.stdout.write(f'   Потенциальных клиентов: {total_communications - clients_count}')
