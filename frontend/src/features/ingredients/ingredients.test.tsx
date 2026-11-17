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
    api.getIngredients.mockResolvedValue({ names: ["정제수", "향료"] });
    api.saveIngredients.mockResolvedValue({ names: ["정제수", "판테놀"] });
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
    api.getIngredients.mockResolvedValue({ names: [] });
    render(<IngredientsPanel id={3} />);
    expect(await screen.findByText(/뒷면의 전성분을 찍어 두면/)).toBeTruthy();
    expect(screen.getByText("붙여 넣기")).toBeTruthy();
  });
});

describe("SuspectCard", () => {
  it("겹친 성분이 있을 때만 숫자와 함께 보여 줌", async () => {
    api.getSuspects.mockResolvedValue({ bad_total: 3, good_total: 2, min_bad: 2, items: [{ name: "향료", bad: 2, good: 1, gap: 0.17 }] });
    render(<SuspectCard />);
    expect(await screen.findByText("향료")).toBeTruthy();
    expect(screen.getByText("안 맞음 2/3 · 다 씀 1/2")).toBeTruthy();
  });

  it("겹친 성분이 없으면 아무것도 안 그림", async () => {
    api.getSuspects.mockResolvedValue({ bad_total: 0, good_total: 0, min_bad: 2, items: [] });
    const { container } = render(<SuspectCard />);
    await waitFor(() => expect(api.getSuspects).toHaveBeenCalled());
    expect(container.innerHTML).toBe("");
  });
});
