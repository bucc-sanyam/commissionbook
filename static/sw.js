self.addEventListener('install', event => event.waitUntil(self.skipWaiting()));
self.addEventListener('activate', event => event.waitUntil(self.clients.claim()));

self.addEventListener('push', event => {
  event.waitUntil(self.registration.showNotification('Alder & Vane', {
    body: 'Open your portfolio to view the latest update.',
    icon: '/static/icon-192.png',
    badge: '/static/icon-192.png',
    tag: 'portfolio-update',
  }));
});

self.addEventListener('notificationclick', event => {
  event.notification.close();
  event.waitUntil((async () => {
    const portal = new URL('/portal', self.location.origin);
    const windows = await self.clients.matchAll({type: 'window', includeUncontrolled: true});
    const existing = windows.find(client => {
      const url = new URL(client.url);
      return url.origin === portal.origin && url.pathname === portal.pathname;
    });
    if (existing) return existing.focus();
    return self.clients.openWindow(portal.href);
  })());
});
