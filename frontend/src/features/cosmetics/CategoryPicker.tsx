import { useState } from "react";
import type { CategoryGroup } from "../../api/types";
import { Icon } from "../../components/Icon";
import { glass } from "../../lib/glass";

interface CategoryPickerProps {
  groups: CategoryGroup[];
  value: string | null;
  onChange: (small: string) => void;
}

export function CategoryPicker({ groups, value, onChange }: CategoryPickerProps) {
  const [open, setOpen] = useState(() => groups.findIndex((g) => value !== null && g.smalls.includes(value)));

  return (
    <div className="cats">
      {groups.map((group, i) => (
        <span key={group.name} style={{ display: "contents" }}>
          <input type="radio" name="big" id={`big-${i}`} hidden checked={open === i} onChange={() => setOpen(i)} />
          <label className={glass("tile", "clear", "bt")} htmlFor={`big-${i}`}><Icon name={group.icon} size={40} />{group.name}</label>
        </span>
      ))}
      {groups.map((group, i) => (
        <div key={group.name} className={open === i ? `chips c${i} open` : `chips c${i}`}>
          {group.smalls.map((small, j) => (
            <span key={small} style={{ display: "contents" }}>
              <input type="radio" name="category" id={`cat-${i}-${j}`} value={small} hidden
                checked={value === small} onChange={() => onChange(small)} />
              <label className={glass("pill", "clear", "chip")} htmlFor={`cat-${i}-${j}`}>{small}</label>
            </span>
          ))}
        </div>
      ))}
    </div>
  );
}
