// AJAX редактирование для админки Django
(function() {
    'use strict';
    
    // Ждем загрузки DOM
    document.addEventListener('DOMContentLoaded', function() {
        initAjaxEdit();
    });
    
    function initAjaxEdit() {
        // Находим все редактируемые поля
        const editableFields = document.querySelectorAll('.ajax-edit-table input, .ajax-edit-table select, .ajax-edit-table textarea');
        
        editableFields.forEach(function(field) {
            // Сохраняем исходное значение
            field.dataset.originalValue = field.value;
            
            // Добавляем обработчики событий
            field.addEventListener('change', handleFieldChange);
            field.addEventListener('blur', handleFieldBlur);
            field.addEventListener('focus', handleFieldFocus);
        });
        
        // Создаем контейнер для статусных сообщений
        createStatusContainer();
    }
    
    function handleFieldChange(event) {
        const field = event.target;
        const row = field.closest('tr');
        const recordId = getRecordId(row);
        const fieldName = getFieldName(field);
        const newValue = field.value;
        
        // Отмечаем поле как измененное
        field.classList.add('field-changed');
        
        // Сохраняем изменения через AJAX
        saveFieldValue(recordId, fieldName, newValue, field);
    }
    
    function handleFieldFocus(event) {
        const field = event.target;
        field.classList.remove('saved-indicator', 'error-indicator');
    }
    
    function handleFieldBlur(event) {
        const field = event.target;
        // Убираем индикатор изменения через некоторое время
        setTimeout(() => {
            field.classList.remove('field-changed');
        }, 1000);
    }
    
    function saveFieldValue(recordId, fieldName, value, fieldElement) {
        // Показываем индикатор сохранения
        fieldElement.classList.add('saving-indicator');
        showStatusMessage('Сохранение...', 'saving');
        
        // Получаем CSRF токен
        const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;
        
        // Подготавливаем данные
        const formData = new FormData();
        formData.append('csrfmiddlewaretoken', csrfToken);
        formData.append('record_id', recordId);
        formData.append('field_name', fieldName);
        formData.append('field_value', value);
        
        // Отправляем AJAX запрос
        fetch('/admin/rental/scooterrentalrecord/ajax_save/', {
            method: 'POST',
            body: formData,
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            }
        })
        .then(response => response.json())
        .then(data => {
            fieldElement.classList.remove('saving-indicator');
            
            if (data.success) {
                fieldElement.classList.add('saved-indicator');
                showStatusMessage('Сохранено!', 'success');
                
                // Обновляем исходное значение
                fieldElement.dataset.originalValue = value;
            } else {
                fieldElement.classList.add('error-indicator');
                showStatusMessage('Ошибка: ' + (data.error || 'Неизвестная ошибка'), 'error');
                
                // Возвращаем исходное значение
                fieldElement.value = fieldElement.dataset.originalValue;
            }
        })
        .catch(error => {
            fieldElement.classList.remove('saving-indicator');
            fieldElement.classList.add('error-indicator');
            showStatusMessage('Ошибка сети: ' + error.message, 'error');
            
            // Возвращаем исходное значение
            fieldElement.value = fieldElement.dataset.originalValue;
        });
    }
    
    function getRecordId(row) {
        // Ищем ID в первой ячейке строки
        const firstCell = row.querySelector('td');
        return firstCell ? firstCell.textContent.trim() : null;
    }
    
    function getFieldName(field) {
        // Получаем имя поля из атрибута name
        const name = field.getAttribute('name');
        if (name) {
            // Убираем префикс формы, если есть
            return name.replace(/^form-\d+-/, '');
        }
        return null;
    }
    
    function createStatusContainer() {
        if (!document.getElementById('ajax-status-container')) {
            const container = document.createElement('div');
            container.id = 'ajax-status-container';
            container.className = 'status-message';
            document.body.appendChild(container);
        }
    }
    
    function showStatusMessage(message, type) {
        const container = document.getElementById('ajax-status-container');
        if (container) {
            container.textContent = message;
            container.className = 'status-message status-' + type;
            container.style.display = 'block';
            
            // Автоматически скрываем сообщение
            setTimeout(() => {
                container.style.display = 'none';
            }, type === 'saving' ? 0 : 3000);
        }
    }
    
    // Обработка горячих клавиш
    document.addEventListener('keydown', function(event) {
        // Ctrl+S для сохранения всех изменений
        if (event.ctrlKey && event.key === 's') {
            event.preventDefault();
            saveAllChanges();
        }
    });
    
    function saveAllChanges() {
        const changedFields = document.querySelectorAll('.field-changed');
        if (changedFields.length === 0) {
            showStatusMessage('Нет изменений для сохранения', 'success');
            return;
        }
        
        showStatusMessage(`Сохранение ${changedFields.length} изменений...`, 'saving');
        
        changedFields.forEach(field => {
            field.dispatchEvent(new Event('change'));
        });
    }
    
    // Предотвращение потери данных при уходе со страницы
    window.addEventListener('beforeunload', function(event) {
        const changedFields = document.querySelectorAll('.field-changed');
        if (changedFields.length > 0) {
            event.preventDefault();
            event.returnValue = 'У вас есть несохраненные изменения. Вы уверены, что хотите покинуть страницу?';
            return event.returnValue;
        }
    });
    
})();
