import { Icon } from "../../components/Icon";
import { glass } from "../../lib/glass";

export type PaoPick = "6" | "12" | "direct" | "guess";

const CHOICES: [PaoPick, string, string][] = [
  ["6", "pao_6", "6개월"],
  ["12", "pao_12", "12개월"],
  ["direct", "pao_direct", "직접 입력"],
  ["guess", "pao_guess", "모르겠어요"],
];

export function firstPick(month: number | null, guessed: boolean): PaoPick {
  if (guessed || month === null) {
    return "guess";
  }
  if (month === 6 || month === 12) {
    return month === 6 ? "6" : "12";
  }
  return "direct";
}

interface PaoPickerProps {
  pick: PaoPick;
  month: string;
  onPick: (pick: PaoPick) => void;
  onMonth: (month: string) => void;
}

export function PaoPicker({ pick, month, onPick, onMonth }: PaoPickerProps) {
  return (
    <div className="jars">
      {CHOICES.map(([value, icon, text]) => (
        <span key={value} style={{ display: "contents" }}>
          <input type="radio" name="pao_pick" id={`pp-${value}`} value={value} hidden
            checked={pick === value} onChange={() => onPick(value)} />
          <label className={glass("tile", "clear", "jb")} htmlFor={`pp-${value}`}><Icon name={icon} size={38} />{text}</label>
        </span>
      ))}
      <div className={pick === "direct" ? "direct open" : "direct"}>
        <input className="in" name="pao_month" type="number" min="1" value={month} onChange={(e) => onMonth(e.target.value)} /> 개월
      </div>
    </div>
  );
}
