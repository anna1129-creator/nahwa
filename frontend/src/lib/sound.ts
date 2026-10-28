import { readLocal, readSession, writeLocal, writeSession } from "./safeStorage";

const SOUND_KEY = "nahwa-sound";
const BGM_TIME_KEY = "nahwa-bgm-time";
const BGM_SRC = "/static/audio/room.mp3";

let soundOn = readLocal(SOUND_KEY) === "on";
let audioCtx: AudioContext | null = null;
let bgm: HTMLAudioElement | null = null;
let bgmWanted = false;

function ctx(): AudioContext {
  if (!audioCtx) {
    const Ctx = window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
    audioCtx = new Ctx();
  }
  if (audioCtx.state === "suspended") {
    audioCtx.resume();
  }
  return audioCtx;
}

interface NoteOptions {
  type?: OscillatorType;
  to?: number;
  vol?: number;
}

function note(freq: number, at: number, length: number, opt: NoteOptions = {}): void {
  const c = ctx();
  const osc = c.createOscillator();
  const gain = c.createGain();
  const start = c.currentTime + at;
  osc.type = opt.type ?? "sine";
  osc.frequency.setValueAtTime(freq, start);
  if (opt.to) {
    osc.frequency.exponentialRampToValueAtTime(opt.to, start + length);
  }
  gain.gain.setValueAtTime(0.0001, start);
  gain.gain.exponentialRampToValueAtTime(opt.vol ?? 0.16, start + 0.012);
  gain.gain.exponentialRampToValueAtTime(0.0001, start + length);
  osc.connect(gain).connect(c.destination);
  osc.start(start);
  osc.stop(start + length + 0.03);
}

function rustle(at: number, length: number, freq: number, vol: number): void {
  const c = ctx();
  const size = Math.floor(c.sampleRate * length);
  const buffer = c.createBuffer(1, size, c.sampleRate);
  const data = buffer.getChannelData(0);
  for (let i = 0; i < size; i++) {
    data[i] = (Math.random() * 2 - 1) * (1 - i / size);
  }
  const source = c.createBufferSource();
  const filter = c.createBiquadFilter();
  const gain = c.createGain();
  source.buffer = buffer;
  filter.type = "bandpass";
  filter.frequency.value = freq;
  gain.gain.value = vol;
  source.connect(filter).connect(gain).connect(c.destination);
  source.start(c.currentTime + at);
}

const SOUNDS = {
  on: () => { note(659, 0, 0.14); note(880, 0.11, 0.24); },
  mon: () => { note(520, 0, 0.1, { to: 780 }); note(780, 0.09, 0.14, { to: 640 }); },
  nawa: () => { note(196, 0, 0.2, { type: "triangle", to: 165, vol: 0.2 }); },
  plant: () => { note(220, 0, 0.13, { type: "triangle", to: 120, vol: 0.22 }); rustle(0, 0.07, 600, 0.1); },
  water: () => { [0, 0.09, 0.18].forEach((at, i) => note(1250 - i * 160, at, 0.11, { to: 520 - i * 60, vol: 0.12 })); },
  coupon: () => {
    [523, 659, 784, 1047, 1319].forEach((f, i) => note(f, i * 0.07, 0.22, { type: "triangle", vol: 0.18 }));
    note(1568, 0.38, 0.5, { vol: 0.12 });
  },
  pick: () => { [523, 659, 784, 1047].forEach((f, i) => note(f, i * 0.075, 0.2, { type: "triangle", vol: 0.18 })); },
  choose: () => { note(659, 0, 0.09, { type: "triangle" }); note(988, 0.07, 0.16, { type: "triangle" }); },
  pop: () => { note(380, 0, 0.13, { to: 920 }); },
  crack: () => { note(1600, 0, 0.03, { vol: 0.18 }); note(1000, 0.03, 0.06, { to: 800, vol: 0.15 }); },
  open: () => { [784, 1047, 1319].forEach((f, i) => note(f, i * 0.08, 0.3, { vol: 0.1 })); },
  page: () => { note(500, 0, 0.09, { to: 900, vol: 0.07 }); },
} as const;

export type SoundName = keyof typeof SOUNDS;

export function sfx(name: SoundName): void {
  if (!soundOn) {
    return;
  }
  try {
    SOUNDS[name]();
  } catch {
    return;
  }
}

export function isSoundOn(): boolean {
  return soundOn;
}

function playBgm(): void {
  if (!soundOn || !bgmWanted) {
    return;
  }
  if (!bgm) {
    const audio = new Audio(BGM_SRC);
    audio.loop = true;
    audio.volume = 0.35;
    const at = Number(readSession(BGM_TIME_KEY)) || 0;
    audio.addEventListener("loadedmetadata", () => {
      if (at > 0 && at < audio.duration) {
        audio.currentTime = at;
      }
    }, { once: true });
    bgm = audio;
  }
  bgm.play().catch(() => {
    document.addEventListener("pointerdown", () => {
      if (soundOn && bgmWanted) {
        bgm?.play().catch(() => undefined);
      }
    }, { once: true });
  });
}

function pauseBgm(): void {
  bgm?.pause();
}

export function wantBgm(active: boolean): void {
  bgmWanted = active;
  if (active) {
    playBgm();
  } else {
    pauseBgm();
  }
}

export function toggleSound(): boolean {
  soundOn = !soundOn;
  writeLocal(SOUND_KEY, soundOn ? "on" : "off");
  if (soundOn) {
    sfx("on");
    playBgm();
  } else {
    pauseBgm();
  }
  return soundOn;
}

window.addEventListener("pagehide", () => {
  if (bgm && !bgm.paused) {
    writeSession(BGM_TIME_KEY, String(bgm.currentTime));
  }
});

document.addEventListener("visibilitychange", () => {
  if (document.hidden) {
    pauseBgm();
  } else {
    playBgm();
  }
});
