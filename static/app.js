const VAPID_PUBLIC_KEY = "BCZsjt2jD6Y9VaIDaUFge1yoUiLQ78y4eDL0lJ3xODwO7wmdoPWX-rqLgUQxNjhUSxv6e904e-TqN1RGd6hbw2I";

if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/sw.js");
}

const bnt = document.getElementById("notify-btn");

if (bnt) {
    bnt.addEventListener("click", async () => {
        const result = await Notification.requestPermission();
        if (result === "granted") {
            const reg = await navigator.serviceWorker.ready;
            const sub = await reg.pushManager.subscribe({
                userVisibleOnly: true,
                applicationServerKey: VAPID_PUBLIC_KEY,
            });

            await fetch("/subscribe", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(sub),
            }); reg.showNotification("나화", { body: "알림이 켜졌어요 🌸" });
        }
    });
}

const openDate = document.querySelector('input[name="open_date"]');

if (openDate) {
    openDate.form.addEventListener("submit",(event) => {
        const now = new Date();
        const today = now.getFullYear() + "-"
            + String(now.getMonth() + 1).padStart(2, "0") + "-"
            + String(now.getDate()).padStart(2, "0");

            if (openDate.value > today && !confirm("개봉일이 오늘보다 뒤예요. 이대로 저장할까요?")){
                event.preventDefault();
            }
    });
}

const logoutLink = document.querySelector('a[href="/logout"]');

if (logoutLink) {
    logoutLink.addEventListener("click", async (event) => {
        event.preventDefault();
        const reg = await navigator.serviceWorker.ready;
        const sub = await reg.pushManager.getSubscription();
        if (sub) {
            await fetch("/unsubscribe", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(sub),
            });
            await sub.unsubscribe();
        }
        location.href = "/logout";
    });
}

const paoInput = document.querySelector('input[name="pao_month"]');

document.querySelectorAll('input[name="pao_pick"]').forEach((pick) => {
    pick.addEventListener("change", () => {
        if (pick.value === "guess") {
            paoInput.value = "";
        } else if (pick.value !== "direct") {
            paoInput.value = pick.value;
        }
    });
});

window.addEventListener("pageshow", () => {
    document.body.classList.remove("reading");
});
