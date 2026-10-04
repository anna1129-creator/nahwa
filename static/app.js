// 서버가 페이지에 적어 준 공개 키를 쓰고, 없으면(내 컴퓨터) 아래 키를 쓴다
const LOCAL_KEY = "BCZsjt2jD6Y9VaIDaUFge1yoUiLQ78y4eDL0lJ3xODwO7wmdoPWX-rqLgUQxNjhUSxv6e904e-TqN1RGd6hbw2I";
const keyMeta = document.querySelector('meta[name="vapid-key"]');
const VAPID_PUBLIC_KEY = (keyMeta && keyMeta.content) || LOCAL_KEY;
const canPush = "serviceWorker" in navigator && "PushManager" in window;

if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/sw.js");
}

// 이 브라우저의 구독을 서버에 알려 준다
async function saveSubscription(sub) {
    await fetch("/subscribe", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(sub),
    });
}

// 이 브라우저의 구독을 서버와 브라우저 양쪽에서 지운다
async function dropSubscription() {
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
}

// 구독을 만들 때 쓴 키가 지금 키와 같은지 (키가 바뀌면 예전 구독으로는 알림이 안 간다)
function sameKey(sub) {
    const text = VAPID_PUBLIC_KEY + "=".repeat((4 - VAPID_PUBLIC_KEY.length % 4) % 4);
    const raw = atob(text.replace(/-/g, "+").replace(/_/g, "/"));
    const old = new Uint8Array(sub.options.applicationServerKey || []);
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

const alarmOn = document.getElementById("alarm-on");
const alarmOff = document.getElementById("alarm-off");
const alarmWait = document.getElementById("alarm-wait");
const alarmMsg = document.getElementById("alarm-msg");

// 알림 화면: 이 브라우저에서 켜져 있는지 보고 맞는 쪽을 보여 준다
async function showAlarmState() {
    if (!alarmOn) {
        return;
    }
    let sub = null;
    if (canPush) {
        const reg = await navigator.serviceWorker.ready;
        sub = await reg.pushManager.getSubscription();
        if (sub && !sameKey(sub)) {
            await dropSubscription();
            sub = null;
        }
        if (sub) {
            await saveSubscription(sub);
        }
    } else {
        alarmMsg.textContent = "이 브라우저에서는 알림을 쓸 수 없어요. 아이폰은 홈 화면에 추가한 뒤에 켤 수 있어요.";
    }
    alarmWait.hidden = true;
    alarmOn.hidden = !sub;
    alarmOff.hidden = !!sub;
}
showAlarmState();

const bnt = document.getElementById("notify-btn");

if (bnt) {
    bnt.addEventListener("click", async () => {
        if (!canPush) {
            return;
        }
        const result = await Notification.requestPermission();
        if (result === "granted") {
            const reg = await navigator.serviceWorker.ready;
            const sub = await reg.pushManager.subscribe({
                userVisibleOnly: true,
                applicationServerKey: VAPID_PUBLIC_KEY,
            });

            await saveSubscription(sub);
            reg.showNotification("나화", { body: "알림이 켜졌어요 🌸" });
            showAlarmState();
        } else {
            alarmMsg.textContent = "알림이 막혀 있어요. 브라우저 설정에서 이 사이트의 알림을 허용해 주세요.";
        }
    });
}

const alarmOffBtn = document.getElementById("alarm-off-btn");

if (alarmOffBtn) {
    alarmOffBtn.addEventListener("click", async () => {
        await dropSubscription();
        showAlarmState();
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
        if (canPush) {
            await dropSubscription();
        }
        location.href = "/logout";
    });
}

// 홈: 나화몬을 누르면 말풍선이 한 가지씩 바뀌고, 다 보면 처음 말로 돌아온다
const monBtn = document.getElementById("mon-btn");

if (monBtn) {
    const monSay = document.getElementById("mon-say");
    const monTap = document.getElementById("mon-tap");
    const firstSay = monSay.innerHTML;
    const tips = [
        "<b>알고 있었나요?</b><br>상자의 날짜는 <b>뜯기 전</b>까지예요.",
        "뜯은 뒤에는 상자의<br><b>통 그림(6M, 12M)</b>만큼만 써요.",
        "<b>뜯은 날</b>만 적어 두면<br>나화가 세어 줄게요.",
    ];
    let step = 0;

    monBtn.addEventListener("click", () => {
        step = (step + 1) % (tips.length + 1);
        if (step === 0) {
            monSay.innerHTML = firstSay;
            monTap.textContent = "눌러 보세요";
            return;
        }
        let dots = "";
        for (let i = 1; i <= tips.length; i++) {
            dots += i === step ? "<b>●</b>" : "○";
        }
        monSay.innerHTML = tips[step - 1] + '<div class="dots3">' + dots + "</div>";
        monTap.textContent = "또 눌러 보세요";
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


// 포춘쿠키: 병에서 꺼내기(s1) → 쪽지 당기기 → 쪼개기(s3) → 쪽지 펼치기(s4). 하루에 한 번만
const fcStage = document.getElementById("fc-stage");

if (fcStage) {
    const fcHint = document.getElementById("fc-hint");
    const fcCookie = fcStage.querySelector(".fc-cookie");
    const fcTail = fcStage.querySelector(".fc-tail");
    const today = fcStage.dataset.day;
    let opened = null;
    try {
        opened = localStorage.getItem("fortune-opened");
    } catch (e) {}

    function takeOut() {
        if (fcStage.classList.contains("s1")) {
            return;
        }
        fcStage.classList.add("s1");
        fcHint.textContent = "쪽지를 아래로 당겨 보세요";
    }

    function crack() {
        if (fcStage.classList.contains("s3")) {
            return;
        }
        fcHint.textContent = "";
        fcCookie.classList.add("fc-shake");
        setTimeout(() => {
            fcCookie.classList.remove("fc-shake");
            fcStage.classList.add("s3");
        }, 450);
        setTimeout(() => {
            fcStage.classList.add("s4");
        }, 800);
        try {
            localStorage.setItem("fortune-opened", today);
        } catch (e) {}
    }

    if (opened === today) {
        fcStage.classList.add("fc-skip", "s1", "s3", "s4");
        fcHint.textContent = "";
    }

    fcStage.querySelector(".fc-jar").addEventListener("click", takeOut);
    fcCookie.addEventListener("click", crack);

    let startY = null;
    fcTail.addEventListener("pointerdown", (event) => {
        startY = event.clientY;
        fcTail.classList.add("dragging");
        fcTail.setPointerCapture(event.pointerId);
    });
    fcTail.addEventListener("pointermove", (event) => {
        if (startY === null) {
            return;
        }
        const dy = Math.max(0, Math.min(150, event.clientY - startY));
        fcTail.style.height = (44 + dy) + "px";
    });
    fcTail.addEventListener("pointerup", (event) => {
        const dy = event.clientY - startY;
        startY = null;
        fcTail.classList.remove("dragging");
        if (dy > 90 || dy < 5) {
            crack();
        } else {
            fcTail.style.height = "";
        }
    });
}
