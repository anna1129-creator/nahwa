self.addEventListener("install", () => console.log("서비스워커 설치됨"));

self.addEventListener("push", (event) => {
    const data = event.data.json();
    event.waitUntil(
        self.registration.showNotification(data.title, {body: data.body, icon: "/static/icon-192.png", badge: "/static/icon-badge.png" })
    );
});

self.addEventListener("notificationclick", (event) => {
    event.notification.close();
    event.waitUntil(clients.openWindow("/list"));
});