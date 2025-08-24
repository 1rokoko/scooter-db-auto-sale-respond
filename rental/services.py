"""
Сервисы для работы с внешними API и бизнес-логикой
"""
import requests
import json
import logging
from typing import List, Dict, Optional
from django.conf import settings
from django.utils import timezone
from .models import Customer, ChatHistory

logger = logging.getLogger(__name__)


class DeepSeekAPIClient:
    """
    Клиент для работы с DeepSeek API
    Совместим с OpenAI API формат
    """
    
    def __init__(self):
        self.api_key = settings.DEEPSEEK_API_KEY
        self.base_url = settings.DEEPSEEK_BASE_URL
        self.model = settings.DEEPSEEK_MODEL
        self.max_tokens = settings.DEEPSEEK_MAX_TOKENS
        self.temperature = settings.DEEPSEEK_TEMPERATURE
        
        if not self.api_key:
            raise ValueError("DEEPSEEK_API_KEY не настроен в переменных окружения")
    
    def _make_request(self, messages: List[Dict], **kwargs) -> Dict:
        """
        Выполняет запрос к DeepSeek API
        """
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            'model': self.model,
            'messages': messages,
            'max_tokens': kwargs.get('max_tokens', self.max_tokens),
            'temperature': kwargs.get('temperature', self.temperature),
            'stream': False
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Ошибка запроса к DeepSeek API: {e}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Ошибка декодирования ответа DeepSeek API: {e}")
            raise
    
    def generate_response(self, customer: Customer, user_message: str, 
                         context_messages: List[Dict] = None) -> str:
        """
        Генерирует ответ для клиента на основе истории переписки
        """
        # Получаем контекст из истории переписки
        if context_messages is None:
            context_messages = self._get_customer_context(customer)
        
        # Формируем системный промпт
        system_prompt = self._build_system_prompt(customer)
        
        # Формируем сообщения для API
        messages = [
            {"role": "system", "content": system_prompt}
        ]
        
        # Добавляем контекст из истории
        messages.extend(context_messages)
        
        # Добавляем текущее сообщение пользователя
        messages.append({"role": "user", "content": user_message})
        
        try:
            response = self._make_request(messages)
            ai_response = response['choices'][0]['message']['content']
            
            # Сохраняем в историю чата
            self._save_chat_interaction(customer, user_message, ai_response)
            
            return ai_response
            
        except Exception as e:
            logger.error(f"Ошибка генерации ответа для клиента {customer.id}: {e}")
            return "Извините, произошла ошибка. Пожалуйста, попробуйте позже или свяжитесь с нами напрямую."
    
    def _get_customer_context(self, customer: Customer, limit: int = 10) -> List[Dict]:
        """
        Получает контекст из истории переписки с клиентом
        """
        chat_history = ChatHistory.objects.filter(
            customer=customer
        ).order_by('-message_timestamp')[:limit]
        
        messages = []
        for chat in reversed(chat_history):  # Обращаем порядок для хронологии
            role = "user" if chat.message_type == "incoming" else "assistant"
            messages.append({
                "role": role,
                "content": chat.message_text
            })
        
        return messages
    
    def _build_system_prompt(self, customer: Customer) -> str:
        """
        Создает системный промпт с информацией о клиенте и бизнесе
        """
        # Получаем информацию об активных арендах
        active_rentals = customer.rentals.filter(status='active')
        rental_info = ""
        if active_rentals.exists():
            rental_info = f"\nУ клиента есть активная аренда: {active_rentals.first().scooter}"
        
        return f"""Вы - помощник компании по аренде мотоциклов в Пхукете, Таиланд.

Информация о клиенте:
- Имя: {customer.name}
- Телефон: {customer.phone_number}
- Telegram: {customer.telegram_username or 'не указан'}
{rental_info}

Ваши задачи:
1. Отвечать на вопросы о аренде мотоциклов
2. Помогать с техническими проблемами
3. Предоставлять информацию о ценах и условиях
4. Быть дружелюбным и профессиональным

Отвечайте на русском языке, будьте краткими и полезными.
Если не знаете ответ, предложите связаться с менеджером.
"""
    
    def _save_chat_interaction(self, customer: Customer, user_message: str, 
                              ai_response: str, platform: str = 'telegram'):
        """
        Сохраняет взаимодействие в историю чата
        """
        try:
            # Сохраняем сообщение пользователя
            ChatHistory.objects.create(
                customer=customer,
                platform=platform,
                message_type='incoming',
                message_text=user_message,
                message_timestamp=timezone.now(),
                is_processed_by_ai=True
            )
            
            # Сохраняем ответ ИИ
            ChatHistory.objects.create(
                customer=customer,
                platform=platform,
                message_type='outgoing',
                message_text=ai_response,
                message_timestamp=timezone.now(),
                is_processed_by_ai=True,
                ai_response=ai_response
            )
            
        except Exception as e:
            logger.error(f"Ошибка сохранения истории чата: {e}")


class CustomerService:
    """
    Сервис для работы с клиентами
    """
    
    @staticmethod
    def get_or_create_customer(phone_number: str = None, telegram_id: int = None, 
                              name: str = None) -> Customer:
        """
        Получает или создает клиента по номеру телефона или Telegram ID
        """
        if not phone_number and not telegram_id:
            raise ValueError("Необходимо указать номер телефона или Telegram ID")
        
        # Поиск по Telegram ID
        if telegram_id:
            try:
                return Customer.objects.get(telegram_id=telegram_id)
            except Customer.DoesNotExist:
                pass
        
        # Поиск по номеру телефона
        if phone_number:
            try:
                return Customer.objects.get(phone_number=phone_number)
            except Customer.DoesNotExist:
                pass
        
        # Создание нового клиента
        customer_data = {}
        if phone_number:
            customer_data['phone_number'] = phone_number
        if telegram_id:
            customer_data['telegram_id'] = telegram_id
        if name:
            customer_data['name'] = name
        else:
            customer_data['name'] = f"Клиент {phone_number or telegram_id}"
        
        return Customer.objects.create(**customer_data)


# Глобальный экземпляр клиента DeepSeek
deepseek_client = DeepSeekAPIClient()
