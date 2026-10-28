const asked = new Set<string>();

export function loadGlyphs(text: string): void {
  if (!document.fonts || !text) {
    return;
  }
  const fresh = Array.from(new Set(text)).filter((ch) => !asked.has(ch)).join("");
  if (fresh === "") {
    return;
  }
  for (const ch of fresh) {
    asked.add(ch);
  }
  document.fonts.load('20px "Hi Melody"', fresh).catch(() => undefined);
}
