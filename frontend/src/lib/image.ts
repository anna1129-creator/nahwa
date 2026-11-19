// 사진을 서버로 보내기 전에 폰에서 줄인다. 폰 카메라 사진(긴 쪽 4000px 쯤, 몇 MB)을 서버가 Gemini 에 보내는 크기 그대로 JPEG 로.
// 서버는 그 크기 안의 JPEG 를 다시 압축하지 않아서 압축이 한 번만 들어간다. 줄이지 못하거나 줄인 것이 더 크면 원래 파일을 그대로 보낸다

export const BOX_SIDE = 1600;          // 서버 ai/vision.py shrink() 와 같게
export const INGREDIENT_SIDE = 1600;   // 서버 ai/ingredient_reader.py MAX_SIDE 와 같게 (작은 글자라 더 크게)
const QUALITY = 0.9;

export async function drawSmaller(file: Blob, maxSide: number): Promise<HTMLCanvasElement | null> {
  try {
    const bitmap = await createImageBitmap(file);
    const scale = Math.min(1, maxSide / Math.max(bitmap.width, bitmap.height));
    const canvas = document.createElement("canvas");
    canvas.width = Math.round(bitmap.width * scale);
    canvas.height = Math.round(bitmap.height * scale);
    canvas.getContext("2d")?.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
    bitmap.close();
    return canvas;
  } catch {
    return null;
  }
}

export async function smallerPhoto(file: File, maxSide: number): Promise<File> {
  const canvas = await drawSmaller(file, maxSide);
  if (!canvas) return file;
  const blob = await new Promise<Blob | null>((resolve) => canvas.toBlob(resolve, "image/jpeg", QUALITY));
  if (!blob || blob.size >= file.size) return file;
  return new File([blob], "photo.jpg", { type: "image/jpeg" });
}
