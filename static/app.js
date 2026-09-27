if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("/sw.js");
}

const bnt= document.getElementById("notify-btn");

if (bnt) {
    bnt.addEventListener("click", async () =>{
        const result = await Notification.requestPermission();
        if (result === "granted") {
            const reg = await navigator.serviceWorker.ready;
            reg.showNotification("나화", {body: "알림이 켜졌어요 🌸"});
        }
    });
}