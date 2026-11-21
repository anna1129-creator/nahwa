import { useEffect, useState } from "react";
import type { Plot, SeedKind } from "../../api/types";
import { Icon } from "../../components/Icon";
import { glass } from "../../lib/glass";
import { clock } from "../../lib/format";
import { sfx } from "../../lib/sound";

interface PlotSpotProps {
  slot: number;
  plot: Plot | null;
  left: number;
  seeds: number;
  tonics: number;
  kinds: SeedKind[];
  onPlant: (slot: number) => void;
  onWater: (slot: number) => void;
  onPick: (slot: number) => void;
  onShoo: (slot: number) => void;
  onTonic: (slot: number) => void;
}

const GROWING = ["seed", "sprout", "bud"];

function picture(plot: Plot) {
  if (plot.stage === "seed" || plot.stage === "water") {
    return "g_seed";
  }
  if (plot.stage === "sprout" || plot.stage === "water2") {
    return "g_sprout";
  }
  if (plot.stage === "bud") {
    return "g_bud";
  }
  return `g_${plot.kind}`;
}

function look(plot: Plot | null): string {
  if (plot === null) {
    return "empty";
  }
  if (plot.pest > 0) {
    return "bugged";
  }
  if (plot.stage === "water" || plot.stage === "water2") {
    return "thirsty";
  }
  return plot.stage === "bloom" ? "bloom" : "grow";
}

// 벌레: 정해진 횟수만큼 톡톡 누르면 쫓겨난다 (누를 때마다 흔들리고 -1 이 떠오른다)
function Bug({ hp, onGone }: { hp: number; onGone: () => void }) {
  const [hits, setHits] = useState(0);
  const [bumps, setBumps] = useState<number[]>([]);
  const left = Math.max(hp - hits, 0);

  const hit = () => {
    if (left === 0) {
      return;
    }
    sfx("crack");
    setHits(hits + 1);
    setBumps([...bumps, Date.now()]);
    if (left === 1) {
      window.setTimeout(onGone, 260);
    }
  };

  return (
    <button type="button" className={left === 0 ? "g-bug gone" : "g-bug"} onClick={hit} aria-label={`벌레 쫓기, ${left}번 남음`}>
      <span key={hits} className={hits > 0 ? "g-bug-body hurt" : "g-bug-body"}><Icon name="g_bug" size={44} /></span>
      <span className="g-hp">{Array.from({ length: hp }, (_, i) => <i key={i} className={i < left ? "on" : ""} />)}</span>
      {bumps.map((at) => <span key={at} className="g-dmg">-1</span>)}
    </button>
  );
}

export function PlotSpot({ slot, plot, left, seeds, tonics, kinds, onPlant, onWater, onPick, onShoo, onTonic }: PlotSpotProps) {
  const [fresh, setFresh] = useState(0);
  const pest = plot?.pest ?? 0;
  useEffect(() => setFresh((n) => n + 1), [pest]);

  let pill;
  if (plot === null) {
    pill = seeds > 0
      ? <button type="button" className={glass("pill", "clear", "g-pill add")} onClick={() => onPlant(slot)}>+ 씨앗 심기</button>
      : <span className={glass("pill", "clear", "g-pill off")}>씨앗이 없어요</span>;
  } else if (pest > 0) {
    pill = <span className={glass("pill", "clear", "g-pill bugged")}>벌레를 톡톡!</span>;
  } else if (plot.stage === "water" || plot.stage === "water2") {
    pill = <button type="button" className={glass("pill", "sky", "g-pill water")} onClick={() => onWater(slot)}>물 주기</button>;
  } else if (plot.stage === "bloom") {
    const points = kinds.find((k) => k.kind === plot.kind)?.points ?? 0;
    pill = <button type="button" className={glass("pill", "apricot", "g-pill go")} onClick={() => onPick(slot)}>뽑기 +{points}</button>;
  } else {
    pill = (
      <span className={glass("pill", "clear", "g-pill wait")}>
        <span className="g-time">{clock(Math.max(left, 0))}</span>
        <small>{plot.stage === "bud" ? "뒤 활짝" : "후 물 주기"}</small>
      </span>
    );
  }
  const canTonic = plot !== null && pest === 0 && tonics > 0 && GROWING.includes(plot.stage);
  return (
    <div className={`g-spot s${slot} is-${look(plot)}`}>
      <div className="g-dome">
        {plot && <Icon name={picture(plot)} size={54} />}
        {pest > 0 && <Bug key={fresh} hp={pest} onGone={() => onShoo(slot)} />}
      </div>
      <div className="g-base" />
      <div className="g-pills">
        {pill}
        {canTonic && (
          <button type="button" className={glass("circle", "sky", "g-tonic")} onClick={() => onTonic(slot)} aria-label="영양제 주기">
            <Icon name="g_tonic" size={18} />
          </button>
        )}
      </div>
    </div>
  );
}
