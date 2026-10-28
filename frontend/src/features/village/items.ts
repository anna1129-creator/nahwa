// 창고 물건 그림: 꽃은 정원 꽃 그림, 공방에서 만든 것은 그 그림
export function itemIcon(item: string): string {
  return ["daisy", "tulip", "rose", "sunflower"].includes(item) ? `g_${item}` : `v_${item}`;
}
