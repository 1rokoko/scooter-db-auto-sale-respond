from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.contrib.admin.views.decorators import staff_member_required
from .models import ScooterRentalRecord
import json


@staff_member_required
@require_POST
def ajax_save_field(request):
    """
    AJAX endpoint для сохранения отдельного поля записи
    """
    try:
        record_id = request.POST.get('record_id')
        field_name = request.POST.get('field_name')
        field_value = request.POST.get('field_value')

        if not all([record_id, field_name]):
            return JsonResponse({
                'success': False,
                'error': 'Отсутствуют обязательные параметры'
            })

        # Получаем запись
        record = get_object_or_404(ScooterRentalRecord, id=record_id)

        # Проверяем, что поле существует
        if not hasattr(record, field_name):
            return JsonResponse({
                'success': False,
                'error': f'Поле {field_name} не существует'
            })

        # Обрабатываем разные типы полей
        field = record._meta.get_field(field_name)

        # Преобразуем значение в зависимости от типа поля
        if field_value == '':
            processed_value = None
        elif field.get_internal_type() == 'BooleanField':
            processed_value = field_value.lower() in ('true', '1', 'on', 'yes')
        elif field.get_internal_type() in ['IntegerField', 'PositiveIntegerField']:
            processed_value = int(field_value) if field_value else 0
        elif field.get_internal_type() == 'DecimalField':
            processed_value = float(field_value) if field_value else None
        elif field.get_internal_type() == 'DateField':
            from django.utils.dateparse import parse_date
            processed_value = parse_date(field_value) if field_value else None
        else:
            processed_value = field_value

        # Устанавливаем значение и сохраняем
        setattr(record, field_name, processed_value)
        record.save(update_fields=[field_name])

        return JsonResponse({
            'success': True,
            'message': 'Поле успешно сохранено'
        })

    except ValueError as e:
        return JsonResponse({
            'success': False,
            'error': f'Ошибка преобразования значения: {str(e)}'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Ошибка сохранения: {str(e)}'
        })


def scooter_rental_list(request):
    """
    Кастомная страница со списком записей для AJAX редактирования
    """
    records = ScooterRentalRecord.objects.all().order_by('id')

    context = {
        'records': records,
        'title': 'Управление скутерами - AJAX редактирование'
    }

    return render(request, 'rental/scooter_rental_list.html', context)


def deepseek_testing_interface(request):
    """
    Интерфейс для тестирования DeepSeek API с доступом к обеим таблицам
    """
    from .models import CustomerCommunications, Customer, Scooter, DeepSeekPromptTemplate
    from .services import deepseek_client
    import json

    # Получаем всех клиентов из обеих таблиц
    customers = Customer.objects.all()
    communications = CustomerCommunications.objects.all()
    scooters = Scooter.objects.filter(is_available=True)

    # Получаем все промпты для выбора
    prompts = DeepSeekPromptTemplate.objects.all()
    active_prompt = DeepSeekPromptTemplate.get_default_prompt()

    response_data = None
    error_message = None

    if request.method == 'POST':
        try:
            customer_id = request.POST.get('customer_id')
            communication_id = request.POST.get('communication_id')
            test_message = request.POST.get('test_message')
            continue_dialog = request.POST.get('continue_dialog')
            previous_response = request.POST.get('previous_response')
            custom_prompt = request.POST.get('custom_prompt')
            prompt_id = request.POST.get('prompt_id')



            if customer_id:
                # Тестируем с основной таблицей клиентов
                customer = Customer.objects.get(id=customer_id)

                # Определяем какой промпт использовать
                if custom_prompt:
                    base_prompt = custom_prompt
                elif prompt_id:
                    selected_prompt = DeepSeekPromptTemplate.objects.get(id=prompt_id)
                    base_prompt = selected_prompt.system_prompt
                else:
                    base_prompt = active_prompt.system_prompt

                # Создаем контекст с информацией о скутерах
                scooter_info = []
                for scooter in scooters:  # Берем все доступные скутеры
                    scooter_info.append(f"{scooter.model} {scooter.year} ({scooter.power}) - {scooter.old_scooter_number}")

                system_context = f"""{base_prompt}

ИНФОРМАЦИЯ О КЛИЕНТЕ:
- Имя: {customer.name}
- Телефон: {customer.phone_number}
- Telegram: {customer.telegram_username or 'не указан'}
- Активный: {'Да' if customer.is_active else 'Нет'}

ДОСТУПНЫЕ СКУТЕРЫ:
{chr(10).join(scooter_info)}"""

                messages = [
                    {"role": "system", "content": system_context}
                ]

                # Если это продолжение диалога, добавляем предыдущий контекст
                if continue_dialog and previous_response:
                    messages.append({"role": "assistant", "content": previous_response})

                messages.append({"role": "user", "content": test_message})

                api_response = deepseek_client._make_request(messages)
                response_data = {
                    'customer_type': 'Основная таблица клиентов',
                    'customer_info': f"{customer.name} ({customer.phone_number})",
                    'ai_response': api_response['choices'][0]['message']['content'],
                    'context_used': 'Данные клиента + список доступных скутеров'
                }

            elif communication_id:
                # Тестируем с таблицей коммуникаций
                comm = CustomerCommunications.objects.get(id=communication_id)

                # Определяем какой промпт использовать
                if custom_prompt:
                    base_prompt = custom_prompt
                elif prompt_id:
                    selected_prompt = DeepSeekPromptTemplate.objects.get(id=prompt_id)
                    base_prompt = selected_prompt.system_prompt
                else:
                    base_prompt = active_prompt.system_prompt

                # Создаем контекст с информацией о скутерах и истории чата
                scooter_info = []
                for scooter in scooters:  # Берем все доступные скутеры
                    scooter_info.append(f"{scooter.model} {scooter.year} ({scooter.power}) - {scooter.old_scooter_number}")

                chat_history = comm.get_recent_messages(3) if comm.chat_history else []

                system_context = f"""{base_prompt}

ИНФОРМАЦИЯ О КЛИЕНТЕ:
- Имя: {comm.name}
- Телефон: {comm.phone_number}
- Telegram: {comm.telegram_username or 'не указан'}
- Является клиентом: {'Да' if comm.is_client else 'Нет'}
- Арендовал ранее: {'Да' if comm.has_rented_before else 'Нет'}
- Платформа общения: {comm.communication_platform}

ИСТОРИЯ ОБЩЕНИЯ:
{chr(10).join(chat_history) if chat_history else 'История пуста'}

ИНФОРМАЦИЯ ОБ ОБЩЕНИИ С МЕНЕДЖЕРОМ:
{comm.manager_communication_info or 'Нет дополнительной информации'}

ДОСТУПНЫЕ СКУТЕРЫ:
{chr(10).join(scooter_info)}"""

                messages = [
                    {"role": "system", "content": system_context}
                ]

                # Если это продолжение диалога, добавляем предыдущий контекст
                if continue_dialog and previous_response:
                    messages.append({"role": "assistant", "content": previous_response})

                messages.append({"role": "user", "content": test_message})

                api_response = deepseek_client._make_request(messages)
                response_data = {
                    'customer_type': 'Таблица коммуникаций',
                    'customer_info': f"{comm.name} ({comm.phone_number})",
                    'ai_response': api_response['choices'][0]['message']['content'],
                    'context_used': 'Данные коммуникации + история чата + список скутеров'
                }

        except Exception as e:
            error_message = f"Ошибка тестирования: {str(e)}"

    context = {
        'customers': customers,
        'communications': communications,
        'scooters': scooters,
        'prompts': prompts,
        'active_prompt': active_prompt,
        'response_data': response_data,
        'error_message': error_message,
        'title': 'Тестирование DeepSeek API'
    }

    return render(request, 'admin/deepseek_testing.html', context)


def customer_communications_list(request):
    """
    AJAX редактирование коммуникаций с клиентами
    """
    from .models import CustomerCommunications

    # Получаем все записи
    communications = CustomerCommunications.objects.all().order_by('-last_contact_date')

    context = {
        'communications': communications,
        'title': 'Коммуникации с клиентами - AJAX редактирование'
    }

    return render(request, 'rental/customer_communications_list.html', context)


from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import json

@csrf_exempt
def ajax_save_customer_communication_field(request):
    """
    AJAX сохранение поля коммуникации с клиентом
    """
    if request.method == 'POST':
        try:
            from .models import CustomerCommunications

            data = json.loads(request.body)
            record_id = data.get('id')
            field_name = data.get('field')
            value = data.get('value')

            # Получаем запись
            communication = CustomerCommunications.objects.get(id=record_id)

            # Устанавливаем значение поля
            if field_name in ['is_client', 'has_rented_before']:
                # Булевые поля
                setattr(communication, field_name, bool(value))
            else:
                # Текстовые поля
                setattr(communication, field_name, value)

            # Сохраняем
            communication.save()

            return JsonResponse({'success': True, 'message': f'Поле {field_name} сохранено'})

        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

    return JsonResponse({'success': False, 'error': 'Invalid request method'})
