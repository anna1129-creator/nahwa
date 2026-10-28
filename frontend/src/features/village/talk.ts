import type { Order, VillagerId } from "../../api/types";

// 이웃을 누르면 하는 말 (부탁이 있으면 부탁부터)
export const LINES: Record<VillagerId, string[]> = {
  nahwa: ["오늘도 정원에 와 줘서 고마워요!", "꽃이 피면 공방에서 화장품을 만들 수 있어요", "꿀벌집 꿀은 꽉 차면 더 안 모여요. 자주 가져가요!", "꾸미기를 놓으면 마을이 아늑해져요"],
  nawa: ["…물은 내가 줄게", "벌레는 톡톡 쫓으면 돼", "…장미가 제일 좋아", "꾸벅… 졸려"],
  ninan: ["구름처럼 폭신한 크림이 좋아요", "토너는 촉촉해야 해요!", "오늘 하늘이 맑아요"],
  nana: ["장미 틴트 하나만 만들어 줄래요?", "분홍색은 언제나 옳아요", "리본 예쁘죠?"],
  jjon: ["해바라기 오일은 고소한 냄새가 나요", "쿠션 집은 말랑말랑해요", "쫀득쫀득!"],
  kkul: ["꿀벌집에 꿀이 모이면 꼭 가져가요!", "향수병 집은 반짝반짝해요", "별이 좋아요"],
};

export function wantsText(order: Order): string {
  return order.wants.map((w) => `${w.name} ${w.count}`).join(", ");
}

export function lineFor(who: VillagerId, order: Order | undefined, turn: number): string {
  if (order && order.ready) {
    return `부탁이 있어요! ${wantsText(order)}`;
  }
  const lines = LINES[who];
  return lines[turn % lines.length];
}
