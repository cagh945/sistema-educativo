/**
 * Gestión de Datos Offline
 * Sistema de Monitoreo Estudiantil
 * Colegio Campestre El Cafetal
 */

// ==========================================
// CONFIGURACIÓN
// ==========================================

const OFFLINE_CONFIG = {
    STORAGE_KEY: 'colegio_offline_data',
    SYNC_QUEUE_KEY: 'colegio_sync_queue',
    MAX_RETRY_ATTEMPTS: 3,
    SYNC_INTERVAL: 60000 // 1 minuto
};

// ==========================================
// CLASE PRINCIPAL DE GESTIÓN OFFLINE
// ==========================================

class OfflineManager {
    constructor() {
        this.isOnline = navigator.onLine;
        this.syncQueue = this.loadSyncQueue();
        this.initEventListeners();
    }
    
    // ==========================================
    // INICIALIZACIÓN
    // ==========================================
    
    initEventListeners() {
        // Detectar cambios de conectividad
        window.addEventListener('online', () => {
            this.handleOnline();
        });
        
        window.addEventListener('offline', () => {
            this.handleOffline();
        });
        
        // Escuchar mensajes del Service Worker
        if ('serviceWorker' in navigator) {
            navigator.serviceWorker.addEventListener('message', event => {
                this.handleServiceWorkerMessage(event.data);
            });
        }
        
        // Sincronización periódica
        setInterval(() => {
            if (this.isOnline) {
                this.processSyncQueue();
            }
        }, OFFLINE_CONFIG.SYNC_INTERVAL);
    }
    
    // ==========================================
    // MANEJO DE CONECTIVIDAD
    // ==========================================
    
    handleOnline() {
        console.log('🌐 Conexión restaurada');
        this.isOnline = true;
        this.updateStatusIndicator('online');
        this.showNotification('Conexión restaurada. Sincronizando datos...', 'success');
        this.processSyncQueue();
    }
    
    handleOffline() {
        console.log('📴 Conexión perdida - Modo offline activado');
        this.isOnline = false;
        this.updateStatusIndicator('offline');
        this.showNotification('Modo offline activado. Los datos se guardarán localmente.', 'warning');
    }
    
    updateStatusIndicator(status) {
        const indicator = document.getElementById('connectionStatus');
        if (indicator) {
            if (status === 'online') {
                indicator.innerHTML = '<i class="bi bi-wifi"></i> En línea';
                indicator.className = 'badge bg-success';
            } else {
                indicator.innerHTML = '<i class="bi bi-wifi-off"></i> Offline';
                indicator.className = 'badge bg-warning';
            }
        }
    }
    
    // ==========================================
    // GUARDAR DATOS OFFLINE
    // ==========================================
    
    saveAsistenciaOffline(asistenciaData) {
        try {
            // Agregar timestamp
            asistenciaData.timestamp = Date.now();
            asistenciaData.synced = false;
            
            // Agregar a la cola de sincronización
            this.syncQueue.push({
                type: 'asistencia',
                data: asistenciaData,
                attempts: 0
            });
            
            this.saveSyncQueue();
            
            console.log('💾 Asistencia guardada offline:', asistenciaData);
            this.showNotification('Asistencia guardada localmente', 'info');
            
            return true;
        } catch (error) {
            console.error('❌ Error al guardar offline:', error);
            return false;
        }
    }
    
    saveCalificacionOffline(calificacionData) {
        try {
            calificacionData.timestamp = Date.now();
            calificacionData.synced = false;
            
            this.syncQueue.push({
                type: 'calificacion',
                data: calificacionData,
                attempts: 0
            });
            
            this.saveSyncQueue();
            
            console.log('💾 Calificación guardada offline:', calificacionData);
            return true;
        } catch (error) {
            console.error('❌ Error al guardar calificación offline:', error);
            return false;
        }
    }
    
    // ==========================================
    // SINCRONIZACIÓN
    // ==========================================
    
    async processSyncQueue() {
        if (!this.isOnline || this.syncQueue.length === 0) {
            return;
        }
        
        console.log(`🔄 Procesando ${this.syncQueue.length} elementos pendientes...`);
        
        const itemsToSync = [...this.syncQueue];
        const syncedItems = [];
        
        for (const item of itemsToSync) {
            try {
                const success = await this.syncItem(item);
                
                if (success) {
                    syncedItems.push(item);
                    console.log('✅ Item sincronizado:', item.type);
                } else {
                    item.attempts++;
                    
                    if (item.attempts >= OFFLINE_CONFIG.MAX_RETRY_ATTEMPTS) {
                        console.error('❌ Item descartado después de múltiples intentos:', item);
                        syncedItems.push(item); // Remover de la cola
                    }
                }
            } catch (error) {
                console.error('❌ Error al sincronizar item:', error);
                item.attempts++;
            }
        }
        
        // Remover items sincronizados de la cola
        this.syncQueue = this.syncQueue.filter(item => !syncedItems.includes(item));
        this.saveSyncQueue();
        
        if (syncedItems.length > 0) {
            this.showNotification(`${syncedItems.length} registros sincronizados correctamente`, 'success');
        }
    }
    
    async syncItem(item) {
        const endpoint = this.getEndpointForType(item.type);
        
        try {
            const response = await fetch(endpoint, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(item.data)
            });
            
            return response.ok;
        } catch (error) {
            console.error('Error en fetch:', error);
            return false;
        }
    }
    
    getEndpointForType(type) {
        const endpoints = {
            'asistencia': '/api/sync/asistencia',
            'calificacion': '/api/sync/calificacion'
        };
        
        return endpoints[type] || '/api/sync';
    }
    
    // ==========================================
    // STORAGE LOCAL
    // ==========================================
    
    loadSyncQueue() {
        try {
            const stored = localStorage.getItem(OFFLINE_CONFIG.SYNC_QUEUE_KEY);
            return stored ? JSON.parse(stored) : [];
        } catch (error) {
            console.error('Error al cargar cola de sincronización:', error);
            return [];
        }
    }
    
    saveSyncQueue() {
        try {
            localStorage.setItem(
                OFFLINE_CONFIG.SYNC_QUEUE_KEY,
                JSON.stringify(this.syncQueue)
            );
        } catch (error) {
            console.error('Error al guardar cola de sincronización:', error);
        }
    }
    
    clearSyncQueue() {
        this.syncQueue = [];
        localStorage.removeItem(OFFLINE_CONFIG.SYNC_QUEUE_KEY);
        console.log('🧹 Cola de sincronización limpiada');
    }
    
    // ==========================================
    // CACHÉ DE DATOS
    // ==========================================
    
    cacheData(key, data) {
        try {
            const cached = {
                data: data,
                timestamp: Date.now(),
                version: 1
            };
            
            localStorage.setItem(key, JSON.stringify(cached));
            console.log('💾 Datos cacheados:', key);
        } catch (error) {
            console.error('Error al cachear datos:', error);
        }
    }
    
    getCachedData(key, maxAge = 3600000) { // 1 hora por defecto
        try {
            const stored = localStorage.getItem(key);
            
            if (!stored) {
                return null;
            }
            
            const cached = JSON.parse(stored);
            const age = Date.now() - cached.timestamp;
            
            if (age > maxAge) {
                console.log('⏰ Caché expirado:', key);
                localStorage.removeItem(key);
                return null;
            }
            
            console.log('📦 Datos obtenidos del caché:', key);
            return cached.data;
        } catch (error) {
            console.error('Error al obtener datos cacheados:', error);
            return null;
        }
    }
    
    clearCache() {
        const keys = Object.keys(localStorage);
        keys.forEach(key => {
            if (key.startsWith('colegio_cache_')) {
                localStorage.removeItem(key);
            }
        });
        console.log('🧹 Caché limpiado');
    }
    
    // ==========================================
    // ESTADÍSTICAS
    // ==========================================
    
    getOfflineStats() {
        return {
            queueLength: this.syncQueue.length,
            isOnline: this.isOnline,
            lastSync: this.getLastSyncTime(),
            cacheSize: this.getCacheSize()
        };
    }
    
    getLastSyncTime() {
        const lastSync = localStorage.getItem('last_sync_time');
        return lastSync ? parseInt(lastSync) : null;
    }
    
    setLastSyncTime() {
        localStorage.setItem('last_sync_time', Date.now().toString());
    }
    
    getCacheSize() {
        let size = 0;
        for (let key in localStorage) {
            if (localStorage.hasOwnProperty(key)) {
                size += localStorage[key].length + key.length;
            }
        }
        return (size / 1024).toFixed(2) + ' KB';
    }
    
    // ==========================================
    // SERVICE WORKER
    // ==========================================
    
    handleServiceWorkerMessage(message) {
        switch (message.type) {
            case 'SYNC_COMPLETE':
                console.log('✅ Service Worker: Sincronización completada');
                this.showNotification(message.message, 'success');
                break;
                
            case 'SYNC_ERROR':
                console.error('❌ Service Worker: Error en sincronización');
                this.showNotification('Error al sincronizar datos', 'error');
                break;
        }
    }
    
    // ==========================================
    // NOTIFICACIONES
    // ==========================================
    
    showNotification(message, type = 'info') {
        // Usar el sistema de toasts del main.js
        if (window.appUtils && window.appUtils.showToast) {
            window.appUtils.showToast(message, type);
        } else {
            console.log(message);
        }
    }
}

// ==========================================
// INICIALIZACIÓN GLOBAL
// ==========================================

let offlineManager;

document.addEventListener('DOMContentLoaded', () => {
    offlineManager = new OfflineManager();
    
    // Exponer globalmente
    window.offlineManager = offlineManager;
    
    console.log('✅ Offline Manager inicializado');
    
    // Mostrar estadísticas en consola
    console.log('📊 Estadísticas offline:', offlineManager.getOfflineStats());
});

// ==========================================
// EXPORTAR PARA USO GLOBAL
// ==========================================

window.OfflineManager = OfflineManager;

console.log('✅ offline.js cargado');