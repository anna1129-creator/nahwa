// 서버가 페이지에 적어 준 공개 키를 쓰고, 없으면(내 컴퓨터) 아래 키를 쓴다
const LOCAL_KEY = "BCZsjt2jD6Y9VaIDaUFge1yoUiLQ78y4eDL0lJ3xODwO7wmdoPWX-rqLgUQxNjhUSxv6e904e-TqN1RGd6hbw2I";
const keyMeta = document.querySelector('meta[name="vapid-key"]');
const VAPID_PUBLIC_KEY = (keyMeta && keyMeta.content) || LOCAL_KEY;
const canPush = "serviceWorker" in navigator && "PushManager" in window;

if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/sw.js");
}

// 하이멜로디는 글자 묶음별로 나뉘어 오고, 브라우저는 글자가 화면에 처음 보일 때 그 묶음을 받으러 간다.
// 그래서 숨어 있다가 나오는 글(메뉴, 꽃다발 통, 다음 질문, 종류 칩)이나 나중에 바뀌는 글은
// 처음 보이는 순간 잠깐 다른 글꼴(더 큰 기본 글씨)로 나온다. 그 글자들의 묶음을 화면을 열 때 미리 받아 둔다
function loadGlyphs(text) {
    if (document.fonts && text) {
        document.fonts.load('20px "Hi Melody"', text).catch(() => {});
    }
}
loadGlyphs(document.body.textContent + Array.from(document.querySelectorAll("[data-cap]"), (el) => el.dataset.cap).join(""));
if (document.getElementById("sound-btn")) {
    loadGlyphs("♪ 소리 끄기");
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
        "<b>알고 있었나요?</b><br>유통기한 안에만 쓰면 된다고 생각하셨나요?",
        "내 피부에 써도 되는 안전한 날은 <b>개봉 시점</b>부터 달라져요!",
        "화장품에 있는 <b>그림(6M, 12M)</b>만큼만 사용해야 해요.",
    ];
    let step = 0;
    loadGlyphs(tips.join("") + "또 눌러 보세요");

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
    loadGlyphs("쪽지를 아래로 당겨 보세요");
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

// 나화몬 정원: 남은 시간을 1초마다 줄여서 보여 주고, 0이 되면 화면을 새로 읽어 다음 단계로 넘어간다
const gTimes = document.querySelectorAll(".g-time");

if (gTimes.length > 0) {
    const started = Date.now();
    let reloading = false;
    setInterval(() => {
        const passed = Math.floor((Date.now() - started) / 1000);
        gTimes.forEach((el) => {
            const left = Number(el.dataset.left) - passed;
            if (left <= 0) {
                if (!reloading) {
                    reloading = true;
                    location.reload();
                }
                return;
            }
            const d = Math.floor(left / 86400);
            const h = Math.floor((left % 86400) / 3600);
            const m = Math.floor((left % 3600) / 60);
            const s = String(left % 60).padStart(2, "0");
            let text = m + ":" + s;
            if (d > 0) {
                text = h > 0 ? d + "일 " + h + "시간" : d + "일";
            } else if (h > 0) {
                text = h + ":" + String(m).padStart(2, "0") + ":" + s;
            }
            el.textContent = text;
        });
    }, 1000);
}

// 심리테스트: 답을 고르면 고른 표시를 잠깐 보여 주고 다음 질문으로 넘어간다. 마지막 질문이면 답을 모아 보낸다
const quizForm = document.getElementById("quiz");

if (quizForm) {
    const questions = quizForm.querySelectorAll(".qz-q");
    const quizBar = quizForm.querySelector(".qz-bar i");
    const quizWalk = quizForm.querySelector(".qz-walk");
    let answers = "";
    let busy = false;

    quizForm.querySelectorAll(".qz-pick").forEach((button) => {
        button.addEventListener("click", () => {
            if (busy) {
                return;
            }
            busy = true;
            const now = questions[answers.length];
            answers += button.dataset.v;
            button.classList.add("picked");
            now.classList.add("done");
            // 위쪽 막대와 걸어가는 나화몬
            const percent = answers.length / questions.length * 100;
            quizBar.style.width = percent + "%";
            quizWalk.style.left = percent + "%";
            setTimeout(() => {
                if (answers.length === questions.length) {
                    document.getElementById("quiz-answers").value = answers;
                    quizForm.classList.add("finish");
                    setTimeout(() => quizForm.submit(), 1200);
                    return;
                }
                now.classList.remove("on");
                questions[answers.length].classList.add("on");
                busy = false;
            }, 700);
        });
    });
}

// 만화: 컷을 누르면 다음 컷으로 넘어간다. 왼쪽 가장자리를 누르면 앞 컷으로, 옆에 살짝 보이는 컷을 누르면 그 컷으로 간다
const toonBox = document.querySelector(".toon");

if (toonBox) {
    const toonCuts = Array.from(toonBox.querySelectorAll(".cut"));

    toonBox.addEventListener("click", (event) => {
        // 링크나 버튼(넘기기, 퀴즈 보기, 다음 이야기)을 누른 것은 그대로 둔다
        if (event.target.closest("a, button") || toonCuts.length < 2) {
            return;
        }
        const tapped = event.target.closest(".cut");
        if (!tapped) {
            return;
        }
        // 지금 가운데에 있는 컷이 몇 번째인지는 옆으로 밀린 거리로 안다
        const step = toonCuts[1].offsetLeft - toonCuts[0].offsetLeft;
        const current = Math.round(toonBox.scrollLeft / step);
        let target = toonCuts.indexOf(tapped);
        if (target === current) {
            const box = tapped.getBoundingClientRect();
            const back = event.clientX < box.left + box.width * 0.3;
            target = current + (back ? -1 : 1);
        }
        if (toonCuts[target]) {
            toonCuts[target].scrollIntoView({ behavior: "smooth", inline: "center", block: "nearest" });
        }
    });
}

// 나화몬 정원: 물 주기나 뽑기를 눌러 화면이 새로 그려져도, 보고 있던 자리에 그대로 있게 한다
const gScene = document.querySelector(".g-scene");

if (gScene) {
    const KEEP_KEY = "garden-scroll";
    let saved = null;
    try {
        saved = JSON.parse(sessionStorage.getItem(KEEP_KEY));
        sessionStorage.removeItem(KEEP_KEY);
    } catch (error) {
        saved = null;
    }
    // 방금(10초 안에) 정원에서 누른 것일 때만 되돌린다. 다른 곳에 갔다 온 경우에는 맨 위에서 시작한다
    if (saved && Date.now() - saved.at < 10000) {
        const goBack = () => window.scrollTo(0, saved.y);
        goBack();
        // 그림이 다 그려지면 화면 길이가 달라질 수 있어서 한 번 더 맞춘다
        window.addEventListener("load", goBack);
    }
    const remember = () => {
        try {
            sessionStorage.setItem(KEEP_KEY, JSON.stringify({ y: window.scrollY, at: Date.now() }));
        } catch (error) {
            // 저장을 못 하면 전처럼 맨 위에서 시작할 뿐이다
        }
    };
    document.querySelectorAll('form[action^="/garden"]').forEach((form) => {
        form.addEventListener("submit", remember);
    });
    document.querySelectorAll('.g-scene a[href^="/garden"], .g-sheet a[href^="/garden"]').forEach((link) => {
        link.addEventListener("click", remember);
    });
}

// 나화몬 정원: 꽃다발 통을 누르면 딴 꽃을 옆으로 넘겨 보는 판이 열린다.
// 톱니바퀴처럼 한 칸씩 걸리며 돌고(멈추는 자리는 꾸밈 파일의 scroll-snap-stop), 가운데에서 멀수록 작고 옅게, 바퀴 둘레를 따라 기울어 보인다
const bqOpen = document.getElementById("bq-open");

if (bqOpen) {
    const bq = document.getElementById("bq");
    const wheel = document.getElementById("bq-wheel");
    const cap = document.getElementById("bq-cap");
    const items = wheel ? Array.from(wheel.querySelectorAll(".bq-item")) : [];
    let waiting = false;

    const mark = () => {
        waiting = false;
        const box = wheel.getBoundingClientRect();
        const middle = box.left + box.width / 2;
        let best = null;
        let far = Infinity;
        items.forEach((item) => {
            const b = item.getBoundingClientRect();
            const d = Math.abs(b.left + b.width / 2 - middle);
            if (d < far) {
                far = d;
                best = item;
            }
            // r: 가운데에서 몇 칸 떨어졌나 (왼쪽이 음수)
            const r = (b.left + b.width / 2 - middle) / 74;
            const a = Math.min(Math.abs(r), 3);
            item.style.transform = `translateY(${Math.min(a * a * 3, 14)}px) rotate(${r * 14}deg) scale(${1.2 - a * 0.22})`;
            item.style.opacity = String(Math.max(0.25, 1 - a * 0.38));
        });
        if (best) {
            cap.textContent = best.dataset.cap;
        }
    };

    bqOpen.addEventListener("click", () => {
        bq.hidden = false;
        if (wheel) {
            wheel.scrollLeft = 0;
            mark();
        }
    });
    bq.querySelectorAll("[data-close]").forEach((el) => {
        el.addEventListener("click", (event) => {
            event.preventDefault();
            bq.hidden = true;
        });
    });
    if (wheel) {
        // 넘기는 동안 화면이 그려질 때마다 한 번씩만 가운데를 다시 찾는다
        wheel.addEventListener("scroll", () => {
            if (!waiting) {
                waiting = true;
                requestAnimationFrame(mark);
            }
        });
    }
}

// 누른 자리에 흰 동그라미가 퍼졌다 사라진다 (폰 브라우저가 그리는 파란 네모 대신)
const tapLayer = document.createElement("div");
tapLayer.className = "tap-layer";
document.body.appendChild(tapLayer);

document.addEventListener("pointerdown", (event) => {
    if (!event.target.closest("a, button, label, .btn")) {
        return;
    }
    const dot = document.createElement("span");
    dot.className = "tap-dot";
    dot.style.left = event.clientX + "px";
    dot.style.top = event.clientY + "px";
    tapLayer.appendChild(dot);
    dot.addEventListener("animationend", () => dot.remove());
});
