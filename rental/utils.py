"""
Утилиты для работы с чат-ботом и контекстом
"""
from typing import Dict, List, Optional
from django.utils import timezone
from .models import Customer, ChatHistory
from .services import deepseek_client


def process_incoming_message(customer_identifier: str, message_text: str, 
                           platform: str = 'telegram', 
                           identifier_type: str = 'telegram_id') -> str:
    """
    Обрабатывает входящее сообщение от клиента и возвращает ответ
    
    Args:
        customer_identifier: ID клиента (telegram_id или phone_number)
        message_text: Текст сообщения
        platform: Платформа (telegram, whatsapp, etc.)
        identifier_type: Тип идентификатора ('telegram_id' или 'phone_number')
    
    Returns:
        Ответ от DeepSeek API
    """
    try:
        # Получаем или создаем клиента
        if identifier_type == 'telegram_id':
            customer = get_or_create_customer_by_telegram(int(customer_identifier))
        else:
            customer = get_or_create_customer_by_phone(customer_identifier)
        
        # Генерируем ответ через DeepSeek
        response = deepseek_client.generate_response(
            customer=customer,
            user_message=message_text
        )
        
        return response
        
    except Exception as e:
        print(f"Ошибка обработки сообщения: {e}")
        return "Извините, произошла ошибка. Пожалуйста, попробуйте позже."


def get_or_create_customer_by_telegram(telegram_id: int, 
                                     username: str = None, 
                                     first_name: str = None) -> Customer:
    """
    Получает или создает клиента по Telegram ID
    """
    try:
        customer = Customer.objects.get(telegram_id=telegram_id)
        # Обновляем username если он изменился
        if username and customer.telegram_username != username:
            customer.telegram_username = username
            customer.save()
        return customer
    except Customer.DoesNotExist:
        # Создаем нового клиента
        name = first_name or f"Telegram User {telegram_id}"
        return Customer.objects.create(
            telegram_id=telegram_id,
            telegram_username=username,
            name=name,
            phone_number=f"+{telegram_id}"  # Временный номер телефона
        )


def get_or_create_customer_by_phone(phone_number: str, name: str = None) -> Customer:
    """
    Получает или создает клиента по номеру телефона
    """
    try:
        return Customer.objects.get(phone_number=phone_number)
    except Customer.DoesNotExist:
        return Customer.objects.create(
            phone_number=phone_number,
            name=name or f"Клиент {phone_number}"
        )


def get_customer_chat_summary(customer: Customer, days: int = 30) -> Dict:
    """
    Возвращает сводку по общению с клиентом за указанный период
    """
    from datetime import timedelta
    
    start_date = timezone.now() - timedelta(days=days)
    
    chat_history = ChatHistory.objects.filter(
        customer=customer,
        message_timestamp__gte=start_date
    ).order_by('-message_timestamp')
    
    total_messages = chat_history.count()
    incoming_messages = chat_history.filter(message_type='incoming').count()
    outgoing_messages = chat_history.filter(message_type='outgoing').count()
    ai_processed = chat_history.filter(is_processed_by_ai=True).count()
    
    platforms = chat_history.values_list('platform', flat=True).distinct()
    
    recent_topics = []
    for chat in chat_history[:10]:
        if chat.context_summary:
            recent_topics.append(chat.context_summary)
        elif len(chat.message_text) > 50:
            recent_topics.append(chat.message_text[:50] + "...")
        else:
            recent_topics.append(chat.message_text)
    
    return {
        'total_messages': total_messages,
        'incoming_messages': incoming_messages,
        'outgoing_messages': outgoing_messages,
        'ai_processed_messages': ai_processed,
        'platforms_used': list(platforms),
        'recent_topics': recent_topics,
        'period_days': days
    }


def generate_context_summary(message_text: str) -> str:
    """
    Генерирует краткое содержание сообщения для контекста
    """
    if len(message_text) <= 100:
        return message_text
    
    # Простая логика для создания краткого содержания
    sentences = message_text.split('.')
    if len(sentences) > 1:
        return sentences[0] + "..."
    
    words = message_text.split()
    if len(words) > 15:
        return ' '.join(words[:15]) + "..."
    
    return message_text


def test_deepseek_connection() -> Dict:
    """
    Тестирует подключение к DeepSeek API
    """
    try:
        # Создаем тестового клиента
        test_customer = Customer(
            name="Тестовый клиент",
            phone_number="+1234567890"
        )
        
        # Тестовое сообщение
        test_messages = [
            {"role": "user", "content": "Привет, расскажи о ваших мотоциклах"}
        ]
        
        response = deepseek_client._make_request(test_messages)
        
        return {
            'status': 'success',
            'message': 'Подключение к DeepSeek API работает',
            'response_preview': response['choices'][0]['message']['content'][:100] + "..."
        }
        
    except Exception as e:
        return {
            'status': 'error',
            'message': f'Ошибка подключения к DeepSeek API: {str(e)}'
        }


def bulk_process_chat_history(customer: Customer, limit: int = 50):
    """
    Массовая обработка истории чата для генерации контекстных сводок
    """
    unprocessed_chats = ChatHistory.objects.filter(
        customer=customer,
        context_summary='',
        message_type='incoming'
    )[:limit]
    
    processed_count = 0
    for chat in unprocessed_chats:
        try:
            chat.context_summary = generate_context_summary(chat.message_text)
            chat.save()
            processed_count += 1
        except Exception as e:
            print(f"Ошибка обработки сообщения {chat.id}: {e}")
    
    return processed_count


def get_customer_rental_context(customer: Customer) -> str:
    """
    Возвращает контекст об арендах клиента для DeepSeek
    """
    active_rentals = customer.rentals.filter(status='active')
    completed_rentals = customer.rentals.filter(status='completed').count()
    
    context = f"Клиент {customer.name}:\n"
    
    if active_rentals.exists():
        for rental in active_rentals:
            context += f"- Активная аренда: {rental.scooter} с {rental.start_date.date()}\n"
    
    if completed_rentals > 0:
        context += f"- Завершенных аренд: {completed_rentals}\n"
    
    if not active_rentals.exists() and completed_rentals == 0:
        context += "- Новый клиент, аренд не было\n"
    
    return context
