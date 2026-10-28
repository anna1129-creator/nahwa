import { Link } from "react-router-dom";
import { glass } from "../../lib/glass";

interface BackHeadProps {
  title?: string;
  to?: string;
  label?: string;
}

export function BackHead({ title = "", to = "/room", label = "나화몬 방" }: BackHeadProps) {
  return (
    <>
      <Link className={glass("pill", "clear", "back")} to={to}>‹ {label}</Link>
      {title !== "" && <h1>{title}</h1>}
    </>
  );
}
