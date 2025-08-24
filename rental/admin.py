from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import Customer, Scooter, ScooterMaintenance, Rental, PricingTier, ChatHistory, ScooterRentalRecord, CustomerCommunications, DeepSeekPromptTemplate


# Инлайны для связанных моделей
class RentalInline(admin.TabularInline):
    """Инлайн для аренды в карточке клиента"""
    model = Rental
    extra = 0
    readonly_fields = ['created_at', 'duration_display']
    fields = ['scooter', 'start_date', 'end_date', 'status', 'daily_rate', 'duration_display']

    def duration_display(self, obj):
        if obj.pk:
            return f"{obj.duration_days()} дней"
        return "-"
    duration_display.short_description = 'Дней'


class ChatHistoryInline(admin.TabularInline):
    """Инлайн для истории чатов в карточке клиента"""
    model = ChatHistory
    extra = 0
    readonly_fields = ['message_timestamp', 'created_at']
    fields = ['platform', 'message_type', 'message_text', 'is_processed_by_ai', 'message_timestamp']

    def get_queryset(self, request):
        """Показываем только последние 10 сообщений"""
        qs = super().get_queryset(request)
        return qs.order_by('-message_timestamp')[:10]


class ScooterMaintenanceInline(admin.StackedInline):
    """Инлайн для технического обслуживания в карточке скутера"""
    model = ScooterMaintenance
    extra = 0

    fieldsets = (
        ('Жидкости и расходники (км)', {
            'fields': (
                ('engine_oil_km', 'gear_oil_km'),
                ('radiator_water_km', 'air_filter_km'),
                ('spark_plugs_km',)
            )
        }),
        ('Тормоза (км)', {
            'fields': (('front_brakes_km', 'rear_brakes_km'),)
        }),
        ('Документы', {
            'fields': (('tech_inspection_date', 'insurance_date'),)
        }),
    )


class PricingTierInline(admin.TabularInline):
    """Инлайн для тарифов в карточке скутера"""
    model = PricingTier
    extra = 0
    fields = ['base_price', 'days_1_3', 'days_4_7', 'days_7_14', 'is_active']


# УДАЛЕНО: @admin.register(Customer) - Клиенты
# УДАЛЕНО: @admin.register(Scooter) - Скутеры


# УДАЛЕНО: @admin.register(ScooterMaintenance) - Техническое обслуживание


# УДАЛЕНО: @admin.register(Rental) - Аренды


# УДАЛЕНО: @admin.register(PricingTier) - Тарифы


# УДАЛЕНО: @admin.register(ChatHistory) - История чатов


# Дополнительные действия для админки
from django.http import JsonResponse
from django.shortcuts import render
from django.urls import path
from .utils import test_deepseek_connection, get_customer_chat_summary


def test_deepseek_api(request):
    """Тестирование DeepSeek API"""
    if request.method == 'POST':
        result = test_deepseek_connection()
        return JsonResponse(result)

    return render(request, 'admin/test_deepseek.html')


def customer_chat_summary_view(request, customer_id):
    """Просмотр сводки по общению с клиентом"""
    try:
        customer = Customer.objects.get(id=customer_id)
        summary = get_customer_chat_summary(customer)
        return JsonResponse({
            'status': 'success',
            'customer': customer.name,
            'summary': summary
        })
    except Customer.DoesNotExist:
        return JsonResponse({
            'status': 'error',
            'message': 'Клиент не найден'
        })


# Добавляем дополнительные действия в админку
def get_admin_urls():
    """Дополнительные URL для админки"""
    from .views import ajax_save_field, deepseek_testing_interface
    return [
        path('test-deepseek/', test_deepseek_api, name='test_deepseek'),
        path('deepseek-testing/', deepseek_testing_interface, name='deepseek_testing'),
        path('customer/<int:customer_id>/chat-summary/',
             customer_chat_summary_view, name='customer_chat_summary'),
        path('rental/scooterrentalrecord/ajax_save/',
             ajax_save_field, name='ajax_save_field'),
    ]


# Настройка заголовков админки
admin.site.site_header = "Система аренды мотоциклов"
admin.site.site_title = "Админ панель"
admin.site.index_title = "Управление арендой мотоциклов"

# УДАЛЕНО: @admin.register(ScooterRentalRecord) - Записи о скутерах
# Эта функциональность теперь доступна через /scooters/ URL


# CustomerCommunications теперь управляется через AJAX интерфейс /communications/
# @admin.register(CustomerCommunications)
class CustomerCommunicationsAdmin(admin.ModelAdmin):
    """Административная панель для коммуникаций с клиентами"""
    list_display = [
        'name', 'phone_number', 'telegram_username', 'is_client', 'has_rented_before',
        'communication_platform', 'manager_communication_info_short', 'first_contact_date', 'last_contact_date'
    ]
    list_filter = ['is_client', 'has_rented_before', 'communication_platform', 'first_contact_date']
    search_fields = ['name', 'phone_number', 'telegram_username']
    readonly_fields = ['first_contact_date', 'last_contact_date']
    list_editable = [
        'phone_number', 'telegram_username', 'is_client', 'has_rented_before',
        'communication_platform'
    ]
    list_display_links = ['name']
    list_per_page = 50

    # Включаем AJAX для редактирования
    list_editable_ajax = True

    class Media:
        css = {
            'all': ('admin/css/ajax_edit.css',)
        }
        js = ('admin/js/ajax_edit.js',)

    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'phone_number', 'telegram_username', 'is_client', 'has_rented_before')
        }),
        ('Коммуникация', {
            'fields': ('communication_platform', 'chat_history', 'manager_communication_info')
        }),
        ('Связи', {
            'fields': ('related_customer',)
        }),
        ('Дополнительно', {
            'fields': ('notes', 'first_contact_date', 'last_contact_date'),
            'classes': ('collapse',)
        }),
    )

    def get_queryset(self, request):
        """Оптимизируем запросы"""
        return super().get_queryset(request).select_related('related_customer')

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        """Настраиваем виджеты для полей"""
        if db_field.name == 'chat_history':
            kwargs['widget'] = admin.widgets.AdminTextareaWidget(attrs={'rows': 15, 'cols': 80})
        elif db_field.name == 'manager_communication_info':
            kwargs['widget'] = admin.widgets.AdminTextareaWidget(attrs={'rows': 10, 'cols': 80})
        return super().formfield_for_dbfield(db_field, request, **kwargs)

    def manager_communication_info_short(self, obj):
        """Сокращенная версия информации об общении с менеджером"""
        if obj.manager_communication_info:
            if len(obj.manager_communication_info) > 50:
                return obj.manager_communication_info[:50] + '...'
            return obj.manager_communication_info
        return '-'
    manager_communication_info_short.short_description = 'Общение с менеджером'

    def get_changelist_form(self, request, **kwargs):
        """
        Возвращает форму для редактирования в списке
        """
        from django import forms

        class CustomerCommunicationsChangelistForm(forms.ModelForm):
            class Meta:
                model = CustomerCommunications
                fields = '__all__'
                widgets = {
                    'name': forms.TextInput(attrs={'size': 20}),
                    'phone_number': forms.TextInput(attrs={'size': 15}),
                    'telegram_username': forms.TextInput(attrs={'size': 15}),
                    'is_client': forms.CheckboxInput(),
                    'has_rented_before': forms.CheckboxInput(),
                    'communication_platform': forms.Select(),
                }

        return CustomerCommunicationsChangelistForm


@admin.register(DeepSeekPromptTemplate)
class DeepSeekPromptTemplateAdmin(admin.ModelAdmin):
    """Административная панель для промптов DeepSeek AI"""
    list_display = ['name', 'is_active', 'created_at', 'updated_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    list_editable = ['is_active']

    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'description', 'is_active')
        }),
        ('Промпт', {
            'fields': ('system_prompt',)
        }),
        ('Метаданные', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        """Настраиваем виджеты для полей"""
        if db_field.name == 'system_prompt':
            kwargs['widget'] = admin.widgets.AdminTextareaWidget(attrs={'rows': 20, 'cols': 100})
        elif db_field.name == 'description':
            kwargs['widget'] = admin.widgets.AdminTextareaWidget(attrs={'rows': 3, 'cols': 80})
        return super().formfield_for_dbfield(db_field, request, **kwargs)


# Добавляем дополнительные URL
admin_urls = admin.site.urls
admin.site.get_urls = lambda: get_admin_urls() + admin_urls[0]
