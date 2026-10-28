const LOCAL_KEY = "BCZsjt2jD6Y9VaIDaUFge1yoUiLQ78y4eDL0lJ3xODwO7wmdoPWX-rqLgUQxNjhUSxv6e904e-TqN1RGd6hbw2I";

export const canPush = "serviceWorker" in navigator && "PushManager" in window;

function keyOf(serverKey: string): string {
  return serverKey || LOCAL_KEY;
}

function sameKey(sub: PushSubscription, key: string): boolean {
  const text = key + "=".repeat((4 - (key.length % 4)) % 4);
  const raw = atob(text.replace(/-/g, "+").replace(/_/g, "/"));
  const old = new Uint8Array(sub.options.applicationServerKey ?? new ArrayBuffer(0));
  if (old.length !== raw.length) {
    return false;
  }
  for (let i = 0; i < raw.length; i++) {
    if (old[i] !== raw.charCodeAt(i)) {
      return false;
    }
  }
  return true;
}

async function tellServer(path: "/subscribe" | "/unsubscribe", sub: PushSubscription): Promise<void> {
  await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(sub),
    credentials: "same-origin",
  });
}

export async function dropSubscription(): Promise<void> {
  if (!canPush) {
    return;
  }
  const reg = await navigator.serviceWorker.ready;
  const sub = await reg.pushManager.getSubscription();
  if (sub) {
    await tellServer("/unsubscribe", sub);
    await sub.unsubscribe();
  }
}

export async function currentSubscription(serverKey: string): Promise<PushSubscription | null> {
  if (!canPush) {
    return null;
  }
  const reg = await navigator.serviceWorker.ready;
  const sub = await reg.pushManager.getSubscription();
  if (sub && !sameKey(sub, keyOf(serverKey))) {
    await dropSubscription();
    return null;
  }
  if (sub) {
    await tellServer("/subscribe", sub);
  }
  return sub;
}

export async function turnOn(serverKey: string): Promise<"on" | "blocked"> {
  const result = await Notification.requestPermission();
  if (result !== "granted") {
    return "blocked";
  }
  const reg = await navigator.serviceWorker.ready;
  const sub = await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: keyOf(serverKey) });
  await tellServer("/subscribe", sub);
  reg.showNotification("나화", { body: "알림이 켜졌어요 🌸" });
  return "on";
}

export async function logout(): Promise<void> {
  await dropSubscription().catch(() => undefined);
  window.location.href = "/logout";
}
