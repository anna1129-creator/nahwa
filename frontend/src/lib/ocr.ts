// 서버의 사진 읽기(Gemini)가 붐빌 때 폰 안에서 글자를 읽는다 (Tesseract.js, 사진은 폰 밖으로 나가지 않는다)
// 처음 한 번은 읽는 도구와 한글 · 영어 글자 자료를 jsDelivr 에서 받아 폰에 저장해 둔다

export type OcrStep = "prepare" | "read";

const MAX_SIDE = 1600;
const MAX_LINES = 12;
const MAX_LINE = 40;

async function shrink(file: File): Promise<HTMLCanvasElement | File> {
  try {
    const bitmap = await createImageBitmap(file);
    const scale = Math.min(1, MAX_SIDE / Math.max(bitmap.width, bitmap.height));
    const canvas = document.createElement("canvas");
    canvas.width = Math.round(bitmap.width * scale);
    canvas.height = Math.round(bitmap.height * scale);
    canvas.getContext("2d")?.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
    bitmap.close();
    return canvas;
  } catch {
    return file;
  }
}

export async function readTextOnPhone(file: File, onStep: (step: OcrStep, percent: number) => void): Promise<string> {
  onStep("prepare", 0);
  const { createWorker } = await import("tesseract.js");
  const image = await shrink(file);
  const worker = await createWorker(["kor", "eng"], 1, {
    logger: (message) => {
      if (message.status === "recognizing text") {
        onStep("read", Math.round(message.progress * 100));
      }
    },
  });
  try {
    const { data } = await worker.recognize(image);
    return data.text;
  } finally {
    await worker.terminate();
  }
}

export function pickLines(text: string): string[] {
  const lines: string[] = [];
  for (const raw of text.split(/\r?\n/)) {
    const line = raw.replace(/\s+/g, " ").trim();
    const letters = line.replace(/[^0-9A-Za-z가-힣]/g, "");
    if (letters.length < 2 || line.length > MAX_LINE || lines.includes(line)) {
      continue;
    }
    lines.push(line);
    if (lines.length >= MAX_LINES) {
      break;
    }
  }
  return lines;
}

export function findPao(text: string): number | null {
  const fixed = text.replace(/[Il|](?=\d)/g, "1").replace(/(?<=\d)[Oo]/g, "0");
  for (const match of fixed.matchAll(/(?<![\d.])(\d{1,2})\s*(M(?![A-Za-z])|m(?![A-Za-z])|개월)/g)) {
    const month = Number(match[1]);
    if (month >= 1 && month <= 60) {
      return month;
    }
  }
  return null;
}
