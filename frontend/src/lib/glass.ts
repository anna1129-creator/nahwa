export type GlassShape = "card" | "tile" | "pill" | "circle";
export type GlassTint = "clear" | "milk" | "vanilla" | "butter" | "custard" | "apricot" | "sky";

export function glass(shape: GlassShape = "card", tint: GlassTint = "clear", extra = ""): string {
  return ["glass", `gl-${shape}`, `tint-${tint}`, extra].filter(Boolean).join(" ");
}
