import { afterEach, describe, expect, it, vi } from "vitest";
import { BOX_SIDE, INGREDIENT_SIDE, drawSmaller, smallerPhoto } from "./image";

function fakeCamera(width: number, height: number, jpegBytes: number) {
  vi.stubGlobal("createImageBitmap", vi.fn(async () => ({ width, height, close: vi.fn() })));
  vi.spyOn(HTMLCanvasElement.prototype, "getContext").mockReturnValue({ drawImage: vi.fn() } as never);
  vi.spyOn(HTMLCanvasElement.prototype, "toBlob").mockImplementation((done) => done(new Blob([new Uint8Array(jpegBytes)], { type: "image/jpeg" })));
}

afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe("smallerPhoto", () => {
  it("서버가 쓰는 크기로 줄인 JPEG 를 보낸다 (상자 1024px · 전성분 1600px)", async () => {
    fakeCamera(4000, 3000, 600_000);
    expect([BOX_SIDE, INGREDIENT_SIDE]).toEqual([1024, 1600]);
    const canvas = await drawSmaller(new Blob(), INGREDIENT_SIDE);
    expect([canvas?.width, canvas?.height]).toEqual([1600, 1200]);
    const sent = await smallerPhoto(new File([new Uint8Array(4_000_000)], "IMG_0001.HEIC"), INGREDIENT_SIDE);
    expect([sent.name, sent.type, sent.size]).toEqual(["photo.jpg", "image/jpeg", 600_000]);
  });

  it("작은 사진은 키우지 않는다", async () => {
    fakeCamera(800, 600, 50_000);
    const canvas = await drawSmaller(new Blob(), BOX_SIDE);
    expect([canvas?.width, canvas?.height]).toEqual([800, 600]);
  });

  it("줄인 것이 더 크거나 줄이지 못하면 원래 파일 그대로", async () => {
    const original = new File([new Uint8Array(1000)], "a.png", { type: "image/png" });
    fakeCamera(500, 500, 5000);
    expect(await smallerPhoto(original, BOX_SIDE)).toBe(original);
    vi.stubGlobal("createImageBitmap", vi.fn(async () => { throw new Error("못 여는 사진"); }));
    expect(await smallerPhoto(original, BOX_SIDE)).toBe(original);
  });
});
