/**
 * Service Worker - Modo Offline
 * Sistema de Monitoreo Estudiantil
 * Colegio Campestre El Cafetal
 */

const CACHE_NAME = 'colegio-cafetal-v1';
const OFFLINE_URL = '/offline.html';

// Archivos a cachear para modo offline
const CACHE_URLS = [
    '/',
    '/static/css/custom.css',
    '/static/js/main.js',
    '/static/js/offline.js',
    '/dashboard',
    '/asistencia',
    '/estudiantes',
    '/reportes',
    '/alertas',
    // Bootstrap CSS
    'https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css',
    // Bootstrap Icons
    'https://cdn.jsdelivr.net/npm/bootstrap-icons@1.10.0/font/bootstrap-icons.css',
    // Bootstrap JS
    'https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js',
    // Chart.js
    'https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js'
];

// ==========================================
// INSTALACIÓN DEL SERVICE WORKER
// ==========================================

self.addEventListener('install', event => {
    console.log('🔧 Service Worker: Instalando...');
    
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then(cache => {
                console.log('📦 Service Worker: Cacheando archivos...');
                return cache.addAll(CACHE_URLS);
            })
            .then(() => {
                console.log('✅ Service Worker: Instalado correctamente');
                return self.skipWaiting();
            })
            .catch(error => {
                console.error('❌ Error al cachear archivos:', error);
            })
    );
});

// ==========================================
// ACTIVACIÓN DEL SERVICE WORKER
// ==========================================

self.addEventListener('activate', event => {
    console.log('🚀 Service Worker: Activando...');
    
    event.waitUntil(
        caches.keys().then(cacheNames => {
            return Promise.all(
                cacheNames.map(cacheName => {
                    if (cacheName !== CACHE_NAME) {
                        console.log('🗑️ Service Worker: Eliminando caché antigua:', cacheName);
                        return caches.delete(cacheName);
                    }
                })
            );
        }).then(() => {
            console.log('✅ Service Worker: Activado correctamente');
            return self.clients.claim();
        })
    );
});

// ==========================================
// INTERCEPTAR PETICIONES (FETCH)
// ==========================================

self.addEventListener('fetch', event => {
    // Solo cachear peticiones GET
    if (event.request.method !== 'GET') {
        return;
    }
    
    // Estrategia: Network First, luego Cache
    event.respondWith(
        fetch(event.request)
            .then(response => {
                // Si la respuesta es válida, guardarla en caché
                if (response && response.status === 200) {
                    const responseClone = response.clone();
                    
                    caches.open(CACHE_NAME).then(cache => {
                        cache.put(event.request, responseClone);
                    });
                }
                
                return response;
            })
            .catch(() => {
                // Si falla la red, intentar obtener del caché
                return caches.match(event.request)
                    .then(cachedResponse => {
                        if (cachedResponse) {
                            console.log('📦 Sirviendo desde caché:', event.request.url);
                            return cachedResponse;
                        }
                        
                        // Si no está en caché, mostrar página offline
                        if (event.request.mode === 'navigate') {
                            return caches.match(OFFLINE_URL);
                        }
                    });
            })
    );
});

// ==========================================
// SINCRONIZACIÓN EN BACKGROUND
// ==========================================

self.addEventListener('sync', event => {
    console.log('🔄 Service Worker: Sincronización iniciada');
    
    if (event.tag === 'sync-asistencia') {
        event.waitUntil(syncAsistencia());
    }
});

async function syncAsistencia() {
    try {
        // Obtener datos pendientes de sincronización
        const pendientes = await getPendingSyncData();
        
        if (pendientes.length > 0) {
            console.log(`📤 Sincronizando ${pendientes.length} registros...`);
            
            for (const data of pendientes) {
                await fetch('/api/sync', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(data)
                });
            }
            
            // Limpiar datos sincronizados
            await clearSyncedData();
            
            console.log('✅ Sincronización completada');
            
            // Notificar a todos los clientes
            const clients = await self.clients.matchAll();
            clients.forEach(client => {
                client.postMessage({
                    type: 'SYNC_COMPLETE',
                    message: 'Datos sincronizados correctamente'
                });
            });
        }
    } catch (error) {
        console.error('❌ Error en sincronización:', error);
    }
}

// ==========================================
// NOTIFICACIONES PUSH (OPCIONAL)
// ==========================================

self.addEventListener('push', event => {
    const data = event.data.json();
    
    const options = {
        body: data.body,
        icon: '/static/img/logo.png',
        badge: '/static/img/badge.png',
        vibrate: [200, 100, 200],
        data: {
            dateOfArrival: Date.now(),
            primaryKey: 1
        }
    };
    
    event.waitUntil(
        self.registration.showNotification(data.title, options)
    );
});

self.addEventListener('notificationclick', event => {
    event.notification.close();
    
    event.waitUntil(
        clients.openWindow('/')
    );
});

// ==========================================
// UTILIDADES
// ==========================================

async function getPendingSyncData() {
    // Esta función debería obtener datos de IndexedDB
    // Por simplicidad, usamos un array vacío
    return [];
}

async function clearSyncedData() {
    // Limpiar IndexedDB después de sincronizar
    console.log('🧹 Limpiando datos sincronizados');
}

// ==========================================
// MENSAJES DEL CLIENTE
// ==========================================

self.addEventListener('message', event => {
    if (event.data && event.data.type === 'SKIP_WAITING') {
        self.skipWaiting();
    }
    
    if (event.data && event.data.type === 'CACHE_URLS') {
        event.waitUntil(
            caches.open(CACHE_NAME).then(cache => {
                return cache.addAll(event.data.urls);
            })
        );
    }
});

console.log('✅ Service Worker cargado');