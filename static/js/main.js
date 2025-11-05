/**
 * Sistema de Monitoreo Estudiantil
 * Colegio Campestre El Cafetal
 * JavaScript Principal
 */

// ==========================================
// CONFIGURACIÓN GLOBAL
// ==========================================

const CONFIG = {
    API_BASE_URL: '/api',
    OFFLINE_MODE: true,
    AUTO_SAVE: true,
    AUTO_SAVE_INTERVAL: 30000, // 30 segundos
    TOAST_DURATION: 3000
};

// ==========================================
// INICIALIZACIÓN
// ==========================================

document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 Sistema iniciado correctamente');
    
    // Inicializar componentes
    initTooltips();
    initPopovers();
    initDatePickers();
    checkOnlineStatus();
    
    // Registrar Service Worker para modo offline
    if (CONFIG.OFFLINE_MODE && 'serviceWorker' in navigator) {
        registerServiceWorker();
    }
    
    // Auto-guardar formularios
    if (CONFIG.AUTO_SAVE) {
        enableAutoSave();
    }
});

// ==========================================
// SERVICE WORKER (MODO OFFLINE)
// ==========================================

function registerServiceWorker() {
    navigator.serviceWorker.register('/static/js/service-worker.js')
        .then(registration => {
            console.log('✅ Service Worker registrado:', registration);
        })
        .catch(error => {
            console.error('❌ Error al registrar Service Worker:', error);
        });
}

// ==========================================
// ESTADO DE CONEXIÓN
// ==========================================

function checkOnlineStatus() {
    const statusIndicator = document.getElementById('onlineStatus');
    
    function updateStatus() {
        if (navigator.onLine) {
            if (statusIndicator) {
                statusIndicator.innerHTML = '<i class="bi bi-wifi"></i> En línea';
                statusIndicator.className = 'badge bg-success';
            }
            console.log('🌐 Conexión activa');
        } else {
            if (statusIndicator) {
                statusIndicator.innerHTML = '<i class="bi bi-wifi-off"></i> Offline';
                statusIndicator.className = 'badge bg-warning';
            }
            console.log('📴 Modo offline');
        }
    }
    
    window.addEventListener('online', updateStatus);
    window.addEventListener('offline', updateStatus);
    updateStatus();
}

// ==========================================
// TOOLTIPS Y POPOVERS (BOOTSTRAP)
// ==========================================

function initTooltips() {
    const tooltipTriggerList = [].slice.call(
        document.querySelectorAll('[data-bs-toggle="tooltip"]')
    );
    tooltipTriggerList.map(tooltipTriggerEl => 
        new bootstrap.Tooltip(tooltipTriggerEl)
    );
}

function initPopovers() {
    const popoverTriggerList = [].slice.call(
        document.querySelectorAll('[data-bs-toggle="popover"]')
    );
    popoverTriggerList.map(popoverTriggerEl => 
        new bootstrap.Popover(popoverTriggerEl)
    );
}

// ==========================================
// DATE PICKERS
// ==========================================

function initDatePickers() {
    const dateInputs = document.querySelectorAll('input[type="date"]');
    const today = new Date().toISOString().split('T')[0];
    
    dateInputs.forEach(input => {
        if (!input.value) {
            input.value = today;
        }
    });
}

// ==========================================
// SISTEMA DE NOTIFICACIONES (TOASTS)
// ==========================================

function showToast(message, type = 'info') {
    const toastContainer = getOrCreateToastContainer();
    
    const toastId = 'toast-' + Date.now();
    const iconClass = {
        'success': 'bi-check-circle-fill text-success',
        'error': 'bi-x-circle-fill text-danger',
        'warning': 'bi-exclamation-triangle-fill text-warning',
        'info': 'bi-info-circle-fill text-info'
    }[type] || 'bi-info-circle-fill';
    
    const toastHTML = `
        <div id="${toastId}" class="toast align-items-center border-0" role="alert">
            <div class="d-flex">
                <div class="toast-body">
                    <i class="bi ${iconClass} me-2"></i>
                    ${message}
                </div>
                <button type="button" class="btn-close me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        </div>
    `;
    
    toastContainer.insertAdjacentHTML('beforeend', toastHTML);
    
    const toastElement = document.getElementById(toastId);
    const toast = new bootstrap.Toast(toastElement, {
        delay: CONFIG.TOAST_DURATION
    });
    
    toast.show();
    
    // Eliminar del DOM después de ocultar
    toastElement.addEventListener('hidden.bs.toast', () => {
        toastElement.remove();
    });
}

function getOrCreateToastContainer() {
    let container = document.getElementById('toastContainer');
    
    if (!container) {
        container = document.createElement('div');
        container.id = 'toastContainer';
        container.className = 'toast-container position-fixed top-0 end-0 p-3';
        container.style.zIndex = '9999';
        document.body.appendChild(container);
    }
    
    return container;
}

// ==========================================
// AUTO-GUARDAR FORMULARIOS
// ==========================================

function enableAutoSave() {
    const forms = document.querySelectorAll('form[data-autosave="true"]');
    
    forms.forEach(form => {
        let timeoutId;
        const inputs = form.querySelectorAll('input, textarea, select');
        
        inputs.forEach(input => {
            input.addEventListener('input', () => {
                clearTimeout(timeoutId);
                timeoutId = setTimeout(() => {
                    saveFormData(form);
                }, CONFIG.AUTO_SAVE_INTERVAL);
            });
        });
    });
}

function saveFormData(form) {
    const formData = new FormData(form);
    const data = Object.fromEntries(formData);
    
    localStorage.setItem(
        'form_' + form.id,
        JSON.stringify(data)
    );
    
    console.log('💾 Formulario guardado automáticamente');
}

function loadFormData(formId) {
    const savedData = localStorage.getItem('form_' + formId);
    
    if (savedData) {
        const data = JSON.parse(savedData);
        const form = document.getElementById(formId);
        
        Object.keys(data).forEach(key => {
            const input = form.elements[key];
            if (input) {
                input.value = data[key];
            }
        });
        
        console.log('📂 Formulario cargado desde localStorage');
    }
}

// ==========================================
// VALIDACIÓN DE FORMULARIOS
// ==========================================

function validateForm(formId) {
    const form = document.getElementById(formId);
    
    if (!form.checkValidity()) {
        form.classList.add('was-validated');
        showToast('Por favor completa todos los campos requeridos', 'error');
        return false;
    }
    
    return true;
}

// ==========================================
// CONFIRMACIONES
// ==========================================

function confirmAction(message, callback) {
    if (confirm(message)) {
        callback();
    }
}

function confirmDelete(itemName, callback) {
    confirmAction(
        `¿Estás seguro de eliminar "${itemName}"? Esta acción no se puede deshacer.`,
        callback
    );
}

// ==========================================
// BÚSQUEDA EN TIEMPO REAL
// ==========================================

function setupLiveSearch(inputId, tableId, columnIndex = 0) {
    const input = document.getElementById(inputId);
    const table = document.getElementById(tableId);
    
    if (!input || !table) return;
    
    input.addEventListener('input', function() {
        const filter = this.value.toLowerCase();
        const rows = table.getElementsByTagName('tr');
        
        for (let i = 1; i < rows.length; i++) {
            const cell = rows[i].getElementsByTagName('td')[columnIndex];
            
            if (cell) {
                const textValue = cell.textContent || cell.innerText;
                if (textValue.toLowerCase().indexOf(filter) > -1) {
                    rows[i].style.display = '';
                } else {
                    rows[i].style.display = 'none';
                }
            }
        }
    });
}

// ==========================================
// EXPORTAR TABLA A CSV
// ==========================================

function exportTableToCSV(tableId, filename = 'datos.csv') {
    const table = document.getElementById(tableId);
    const rows = table.querySelectorAll('tr');
    
    let csv = [];
    
    rows.forEach(row => {
        const cols = row.querySelectorAll('td, th');
        const csvRow = [];
        
        cols.forEach(col => {
            csvRow.push(col.innerText);
        });
        
        csv.push(csvRow.join(','));
    });
    
    const csvString = csv.join('\n');
    const blob = new Blob([csvString], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    
    const a = document.createElement('a');
    a.setAttribute('href', url);
    a.setAttribute('download', filename);
    a.click();
    
    showToast('Tabla exportada correctamente', 'success');
}

// ==========================================
// IMPRIMIR
// ==========================================

function printPage() {
    window.print();
}

function printElement(elementId) {
    const element = document.getElementById(elementId);
    const printWindow = window.open('', '', 'width=800,height=600');
    
    printWindow.document.write('<html><head><title>Imprimir</title>');
    printWindow.document.write('<link rel="stylesheet" href="/static/css/custom.css">');
    printWindow.document.write('</head><body>');
    printWindow.document.write(element.innerHTML);
    printWindow.document.write('</body></html>');
    
    printWindow.document.close();
    printWindow.print();
}

// ==========================================
// FORMATO DE FECHAS
// ==========================================

function formatDate(dateString) {
    const date = new Date(dateString);
    const options = { 
        year: 'numeric', 
        month: 'long', 
        day: 'numeric' 
    };
    
    return date.toLocaleDateString('es-CO', options);
}

function getCurrentDate() {
    return new Date().toISOString().split('T')[0];
}

// ==========================================
// ESTADÍSTICAS Y CONTADORES
// ==========================================

function animateCounter(elementId, endValue, duration = 1000) {
    const element = document.getElementById(elementId);
    const startValue = 0;
    const increment = endValue / (duration / 16);
    let currentValue = startValue;
    
    const timer = setInterval(() => {
        currentValue += increment;
        
        if (currentValue >= endValue) {
            element.textContent = Math.round(endValue);
            clearInterval(timer);
        } else {
            element.textContent = Math.round(currentValue);
        }
    }, 16);
}

// ==========================================
// LOADING / SPINNER
// ==========================================

function showLoading(elementId) {
    const element = document.getElementById(elementId);
    element.innerHTML = `
        <div class="text-center p-5">
            <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">Cargando...</span>
            </div>
            <p class="mt-3">Cargando datos...</p>
        </div>
    `;
}

function hideLoading(elementId) {
    const element = document.getElementById(elementId);
    element.innerHTML = '';
}

// ==========================================
// API CALLS
// ==========================================

async function apiCall(endpoint, method = 'GET', data = null) {
    const options = {
        method: method,
        headers: {
            'Content-Type': 'application/json'
        }
    };
    
    if (data) {
        options.body = JSON.stringify(data);
    }
    
    try {
        const response = await fetch(CONFIG.API_BASE_URL + endpoint, options);
        
        if (!response.ok) {
            throw new Error('Error en la petición');
        }
        
        return await response.json();
    } catch (error) {
        console.error('Error en API:', error);
        showToast('Error al conectar con el servidor', 'error');
        return null;
    }
}

// ==========================================
// UTILIDADES
// ==========================================

// Copiar al portapapeles
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showToast('Copiado al portapapeles', 'success');
    }).catch(err => {
        console.error('Error al copiar:', err);
        showToast('Error al copiar', 'error');
    });
}

// Scroll suave
function smoothScrollTo(elementId) {
    document.getElementById(elementId).scrollIntoView({ 
        behavior: 'smooth' 
    });
}

// Detectar scroll
window.addEventListener('scroll', function() {
    const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
    const backToTop = document.getElementById('backToTop');
    
    if (backToTop) {
        if (scrollTop > 300) {
            backToTop.style.display = 'block';
        } else {
            backToTop.style.display = 'none';
        }
    }
});

// ==========================================
// EXPORTAR FUNCIONES GLOBALES
// ==========================================

window.appUtils = {
    showToast,
    confirmAction,
    confirmDelete,
    validateForm,
    exportTableToCSV,
    printPage,
    printElement,
    formatDate,
    animateCounter,
    showLoading,
    hideLoading,
    apiCall,
    copyToClipboard,
    smoothScrollTo
};

console.log('✅ main.js cargado correctamente');