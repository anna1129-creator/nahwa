import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

const api = vi.hoisted(() => ({
  getIngredients: vi.fn(),
  saveIngredients: vi.fn(),
  readIngredientPhoto: vi.fn(),
  getSuspects: vi.fn(),
}));
vi.mock("../../api/endpoints", () => api);

import { IngredientsPanel } from "./IngredientsPanel";
import { SuspectCard } from "./SuspectCard";

afterEach(() => {
  cleanup();
  vi.clearAllMocks();
});

describe("IngredientsPanel", () => {
  it("저장된 전성분을 칩으로 보여 주고, 고쳐서 저장하면 새 목록으로", async () => {
    api.getIngredients.mockResolvedValue({ names: ["정제수", "향료"], suspects: [], roles: {} });
    api.saveIngredients.mockResolvedValue({ names: ["정제수", "판테놀"], suspects: [], roles: {} });
    render(<IngredientsPanel id={3} />);
    expect(await screen.findByText("향료")).toBeTruthy();
    fireEvent.click(screen.getByText("고치기"));
    fireEvent.change(screen.getByLabelText(/쉼표나 줄바꿈/), { target: { value: "정제수, 판테놀" } });
    fireEvent.click(screen.getByText("저장"));
    expect(await screen.findByText("판테놀")).toBeTruthy();
    expect(api.saveIngredients).toHaveBeenCalledWith(3, "정제수, 판테놀");
    expect(screen.getByRole("status").textContent).toBe("성분 2개를 저장했어요.");
  });

  it("아직 없으면 찍어 두라고 안내", async () => {
    api.getIngredients.mockResolvedValue({ names: [], suspects: [], roles: {} });
    render(<IngredientsPanel id={3} />);
    expect(await screen.findByText(/뒷면의 전성분을 찍어 두면/)).toBeTruthy();
    expect(screen.getByText("붙여 넣기")).toBeTruthy();
  });
});

describe("IngredientsPanel 안 맞았던 성분", () => {
  it("예전에 안 맞았던 성분은 칩을 다르게 칠하고 이름을 알려 줌", async () => {
    api.getIngredients.mockResolvedValue({ names: ["정제수", "향료", "리모넨"], suspects: ["향료", "리모넨"], roles: {} });
    render(<IngredientsPanel id={3} />);
    expect((await screen.findByText("향료")).closest("li")?.className).toContain("ing-warn");
    expect(screen.getByText("정제수").closest("li")?.className).not.toContain("ing-warn");
    expect(screen.getByText(/예전에 안 맞았던 제품에 자주 있던 성분: 향료 · 리모넨/)).toBeTruthy();
  });

  it("저장한 목록에 있으면 저장 안내에 몇 개인지 붙임", async () => {
    api.getIngredients.mockResolvedValue({ names: [], suspects: [], roles: {} });
    api.saveIngredients.mockResolvedValue({ names: ["정제수", "향료"], suspects: ["향료"], roles: {} });
    render(<IngredientsPanel id={3} />);
    fireEvent.click(await screen.findByText("붙여 넣기"));
    fireEvent.change(screen.getByLabelText(/쉼표나 줄바꿈/), { target: { value: "정제수, 향료" } });
    fireEvent.click(screen.getByText("저장"));
    await waitFor(() => expect(screen.getByRole("status").textContent).toBe("성분 2개를 저장했어요. 그중 1개는 예전에 안 맞았던 제품에 자주 있던 성분이에요."));
  });

  it("사진은 카메라만이 아니라 앨범 · 캡처 화면에서도 고를 수 있음", async () => {
    api.getIngredients.mockResolvedValue({ names: [], suspects: [], roles: {} });
    const { container } = render(<IngredientsPanel id={3} />);
    await screen.findByText("붙여 넣기");
    expect(container.querySelector('input[type="file"]')?.hasAttribute("capture")).toBe(false);
  });
});

describe("IngredientsPanel 하는 일", () => {
  it("성분마다 하는 일을 작게 붙이고, 많은 순으로 모아 보여 줌 (기타 · 용제는 빼고)", async () => {
    api.getIngredients.mockResolvedValue({
      names: ["정제수", "글리세린", "판테놀", "베타인", "향료"],
      suspects: [],
      roles: { 정제수: "용제·베이스", 글리세린: "보습", 판테놀: "진정", 베타인: "보습" },
    });
    render(<IngredientsPanel id={3} />);
    expect((await screen.findByText("글리세린")).closest("li")?.textContent).toBe("글리세린보습");
    expect(screen.getByText("정제수").closest("li")?.textContent).toBe("정제수");
    expect(screen.getByText(/보습 2 · 진정 1/).textContent).toBe("보습 2 · 진정 1 · AI 가 분류한 참고 정보예요");
  });
});

describe("SuspectCard", () => {
  it("겹친 성분이 있을 때만 숫자와 함께 보여 줌", async () => {
    api.getSuspects.mockResolvedValue({ bad_total: 3, good_total: 2, min_bad: 2, items: [{ name: "향료", bad: 2, good: 1, gap: 0.17, role: "향" }] });
    render(<SuspectCard />);
    expect((await screen.findByText("안 맞음 2/3 · 다 씀 1/2")).closest("li")?.textContent).toBe("향료향안 맞음 2/3 · 다 씀 1/2");
  });

  it("겹친 성분이 없으면 아무것도 안 그림", async () => {
    api.getSuspects.mockResolvedValue({ bad_total: 0, good_total: 0, min_bad: 2, items: [] });
    const { container } = render(<SuspectCard />);
    await waitFor(() => expect(api.getSuspects).toHaveBeenCalled());
    expect(container.innerHTML).toBe("");
  });
});
