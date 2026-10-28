import { Link } from "react-router-dom";
import { glass } from "../lib/glass";
import { Page } from "./layout/Page";
import { Note } from "./Note";

interface OopsProps {
  message: string;
  back?: string;
}

export function Oops({ message, back = "/list" }: OopsProps) {
  return (
    <Page title="oopsy! 잠시만요">
      <Note mood="sweat">{message}</Note>
      <Link className={glass("pill", "clear", "go")} to={back}>돌아가기</Link>
    </Page>
  );
}
