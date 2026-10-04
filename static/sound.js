// 소리: 나화몬 방의 소리 버튼으로 켜고 끈다. 기본은 꺼짐이고, 켠 것은 이 기기에만 기억한다.
// 배경 음악은 나화몬 방·만화·정원(body 에 bgm 이 붙은 화면)에서만 나온다.
// 효과음은 소리 파일 없이 코드로 만든다 (Web Audio).
// app.js 와 이름이 겹치지 않게 통째로 함수 안에 넣었다.
(() => {
    const SOUND_KEY = "nahwa-sound";
    const BGM_TIME_KEY = "nahwa-bgm-time";
    const BGM_SRC = "/static/audio/room.mp3";
    let audioCtx = null;
    let bgm = null;
    let sound = false;
    try {
        sound = localStorage.getItem(SOUND_KEY) === "on";
    } catch (e) {}

    function getCtx() {
        if (!audioCtx) {
            const Ctx = window.AudioContext || window.webkitAudioContext;
            audioCtx = new Ctx();
        }
        if (audioCtx.state === "suspended") {
            audioCtx.resume();
        }
        return audioCtx;
    }

    // 음 하나: freq 에서 시작해(to 가 있으면 거기까지 미끄러지고) length 초 동안 작아지며 사라진다
    function note(freq, at, length, opt = {}) {
        const ctx = getCtx();
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        const start = ctx.currentTime + at;
        osc.type = opt.type || "sine";
        osc.frequency.setValueAtTime(freq, start);
        if (opt.to) {
            osc.frequency.exponentialRampToValueAtTime(opt.to, start + length);
        }
        gain.gain.setValueAtTime(0.0001, start);
        gain.gain.exponentialRampToValueAtTime(opt.vol || 0.16, start + 0.012);
        gain.gain.exponentialRampToValueAtTime(0.0001, start + length);
        osc.connect(gain).connect(ctx.destination);
        osc.start(start);
        osc.stop(start + length + 0.03);
    }

    // 바스락 소리: 흰 소음을 걸러서 짧게 낸다 (씨앗이 흙에 떨어지는 소리에만 살짝 섞는다)
    function rustle(at, length, opt = {}) {
        const ctx = getCtx();
        const size = Math.floor(ctx.sampleRate * length);
        const buffer = ctx.createBuffer(1, size, ctx.sampleRate);
        const data = buffer.getChannelData(0);
        for (let i = 0; i < size; i++) {
            data[i] = (Math.random() * 2 - 1) * (1 - i / size);
        }
        const source = ctx.createBufferSource();
        const filter = ctx.createBiquadFilter();
        const gain = ctx.createGain();
        source.buffer = buffer;
        filter.type = opt.filter || "bandpass";
        filter.frequency.value = opt.freq || 2000;
        gain.gain.value = opt.vol || 0.15;
        source.connect(filter).connect(gain).connect(ctx.destination);
        source.start(ctx.currentTime + at);
    }

    // 효과음 모음. 숫자는 음 높이(Hz): 523 도, 659 미, 784 솔, 1047 높은 도
    const SOUNDS = {
        on: () => { note(659, 0, 0.14); note(880, 0.11, 0.24); },                                        // 소리 켜짐: 딩-동
        mon: () => { note(520, 0, 0.1, { to: 780 }); note(780, 0.09, 0.14, { to: 640 }); },             // 나화몬 누르기: 뾱
        nawa: () => { note(196, 0, 0.2, { type: "triangle", to: 165, vol: 0.2 }); },                    // 나와몬 누르기: 흠
        plant: () => { note(220, 0, 0.13, { type: "triangle", to: 120, vol: 0.22 }); rustle(0, 0.07, { freq: 600, vol: 0.1 }); },   // 씨앗 심기: 톡
        water: () => { [0, 0.09, 0.18].forEach((at, i) => note(1250 - i * 160, at, 0.11, { to: 520 - i * 60, vol: 0.12 })); },      // 물 주기: 또르르
        coupon: () => { [523, 659, 784, 1047, 1319].forEach((f, i) => note(f, i * 0.07, 0.22, { type: "triangle", vol: 0.18 })); note(1568, 0.38, 0.5, { vol: 0.12 }); },   // 쿠폰으로 바꾸기: 도미솔도미-솔~
        pick: () => { [523, 659, 784, 1047].forEach((f, i) => note(f, i * 0.075, 0.2, { type: "triangle", vol: 0.18 })); },        // 꽃 뽑기: 도미솔도
        choose: () => { note(659, 0, 0.09, { type: "triangle" }); note(988, 0.07, 0.16, { type: "triangle" }); },   // 심리테스트 답 고르기: 띠딩
        pop: () => { note(380, 0, 0.13, { to: 920 }); },                                                 // 병에서 쿠키 꺼내기: 뽁
        // 아래 셋은 소음으로 만들었더니 드럼처럼 들려서, 다른 소리처럼 음으로 바꿨다
        crack: () => { note(1600, 0, 0.03, { vol: 0.18 }); note(1000, 0.03, 0.06, { to: 800, vol: 0.15 }); },   // 쿠키 쪼개기: 또각
        open: () => { [784, 1047, 1319].forEach((f, i) => note(f, i * 0.08, 0.3, { vol: 0.1 })); },      // 쪽지 펼치기: 띠링 (솔도미)
        page: () => { note(500, 0, 0.09, { to: 900, vol: 0.07 }); },                                     // 만화 컷 넘기기: 슉
    };

    function sfx(name) {
        if (!sound || !SOUNDS[name]) {
            return;
        }
        try {
            SOUNDS[name]();
        } catch (e) {}
    }

    // ── 배경 음악 ──
    function startBgm() {
        if (!sound || !document.body.classList.contains("bgm")) {
            return;
        }
        if (!bgm) {
            bgm = new Audio(BGM_SRC);
            bgm.loop = true;
            bgm.volume = 0.35;
            // 화면을 옮겨도 이어서 들리게, 듣던 자리를 기억했다가 거기서부터 튼다
            let at = 0;
            try {
                at = Number(sessionStorage.getItem(BGM_TIME_KEY)) || 0;
            } catch (e) {}
            bgm.addEventListener("loadedmetadata", () => {
                if (at > 0 && at < bgm.duration) {
                    bgm.currentTime = at;
                }
            }, { once: true });
        }
        bgm.play().catch(() => {
            // 화면을 한 번도 안 눌렀으면 브라우저가 막는다. 처음 누를 때 튼다
            document.addEventListener("pointerdown", () => {
                if (sound) {
                    bgm.play().catch(() => {});
                }
            }, { once: true });
        });
    }

    function stopBgm() {
        if (bgm) {
            bgm.pause();
        }
    }

    window.addEventListener("pagehide", () => {
        if (bgm && !bgm.paused) {
            try {
                sessionStorage.setItem(BGM_TIME_KEY, String(bgm.currentTime));
            } catch (e) {}
        }
    });
    // 다른 앱으로 나가면 멈추고, 돌아오면 다시 튼다
    document.addEventListener("visibilitychange", () => {
        if (document.hidden) {
            stopBgm();
        } else {
            startBgm();
        }
    });

    // ── 소리 버튼 (나화몬 방) ──
    const soundBtn = document.getElementById("sound-btn");

    function showSoundState() {
        if (!soundBtn) {
            return;
        }
        soundBtn.textContent = sound ? "♪ 소리 끄기" : "♪ 소리 켜기";
        soundBtn.classList.toggle("on", sound);
        soundBtn.setAttribute("aria-pressed", String(sound));
    }

    if (soundBtn) {
        soundBtn.addEventListener("click", () => {
            sound = !sound;
            try {
                localStorage.setItem(SOUND_KEY, sound ? "on" : "off");
            } catch (e) {}
            showSoundState();
            if (sound) {
                sfx("on");
                startBgm();
            } else {
                stopBgm();
            }
        });
    }
    showSoundState();
    startBgm();

    // ── 효과음을 낼 곳 ──
    // 나화몬 방: 두 몬을 누르면
    document.querySelectorAll(".rm-who").forEach((who) => {
        who.addEventListener("click", () => sfx(who.classList.contains("b") ? "nawa" : "mon"));
    });

    // 정원: 누르자마자 화면이 넘어가면 소리가 끊기니, 소리를 낸 뒤 조금 있다가 보낸다
    const GARDEN = {
        "/garden/plant": ["plant", 160],
        "/garden/water": ["water", 320],
        "/garden/pick": ["pick", 420],
        "/garden/coupon": ["coupon", 560],
        "/garden/ticket": ["coupon", 560],
    };
    document.querySelectorAll('form[action^="/garden/"]').forEach((form) => {
        form.addEventListener("submit", (event) => {
            const found = GARDEN[form.getAttribute("action")];
            if (!sound || !found) {
                return;
            }
            event.preventDefault();
            sfx(found[0]);
            setTimeout(() => form.submit(), found[1]);
        });
    });

    // 심리테스트: 답을 고를 때, 결과 카드가 뒤집혀 나올 때
    document.querySelectorAll(".qz-pick").forEach((button) => {
        button.addEventListener("click", () => sfx("choose"));
    });
    if (document.querySelector(".qz-card.new")) {
        sfx("coupon");
    }

    // 만화: 컷이 바뀔 때
    const toon = document.querySelector(".toon");
    if (toon) {
        const cuts = toon.querySelectorAll(".cut");
        let current = 0;
        toon.addEventListener("scroll", () => {
            if (cuts.length < 2) {
                return;
            }
            const step = cuts[1].offsetLeft - cuts[0].offsetLeft;
            const index = Math.round(toon.scrollLeft / step);
            if (index !== current) {
                current = index;
                sfx("page");
            }
        }, { passive: true });
    }

    // 포춘쿠키: app.js 가 단계마다 붙이는 표시(s1 꺼냄, s3 쪼갬, s4 펼침)를 보고 소리를 낸다
    const jar = document.getElementById("fc-stage");
    if (jar) {
        const STEPS = { s1: "pop", s3: "crack", s4: "open" };
        let before = jar.className;
        new MutationObserver(() => {
            // 오늘 이미 연 쿠키(fc-skip)는 화면을 열 때 한꺼번에 붙으니 소리를 내지 않는다
            if (!jar.classList.contains("fc-skip")) {
                Object.keys(STEPS).forEach((step) => {
                    if (jar.classList.contains(step) && !before.split(" ").includes(step)) {
                        sfx(STEPS[step]);
                    }
                });
            }
            before = jar.className;
        }).observe(jar, { attributes: true, attributeFilter: ["class"] });
    }

    // 소리 후보를 들어 보는 시안 페이지에서 효과음을 눌러 볼 때 쓴다
    window.nahwaSfx = sfx;
})();
