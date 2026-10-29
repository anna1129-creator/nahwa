import { useState, type ChangeEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { addCosmetic, readPhoto } from "../api/endpoints";
import type { PhotoRead } from "../api/types";
import { Note } from "../components/Note";
import { Page } from "../components/layout/Page";
import { CosmeticForm } from "../features/cosmetics/CosmeticForm";
import { CameraFrame } from "../features/photo/CameraFrame";
import { glass } from "../lib/glass";

export default function PhotoPage() {
  const navigate = useNavigate();
  const [reading, setReading] = useState(false);
  const [read, setRead] = useState<PhotoRead | null>(null);
  const [problem, setProblem] = useState("");

  const choose = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) {
      return;
    }
    setProblem("");
    setReading(true);
    readPhoto(file)
      .then((answer) => setRead(answer.read))
      .catch((e: Error) => setProblem(e.message))
      .finally(() => setReading(false));
  };

  const inputs = (
    <>
      <input type="file" id="cam" accept="image/*" capture="environment" hidden onChange={choose} disabled={reading} />
      <input type="file" id="album" accept="image/*" hidden onChange={choose} disabled={reading} />
    </>
  );

  if (read) {
    return (
      <Page title="맞게 읽었나요?">
        <CosmeticForm
          fromPhoto
          initial={{ brand: read.brand ?? "", name: read.name ?? "", open_date: "", category: null, pao_month: read.pao_month, pao_guessed: false }}
          onSubmit={(input) => addCosmetic(input).then(() => navigate("/list"))}
        />
      </Page>
    );
  }
  if (problem) {
    return (
      <Page title="잠시만요" tab="camera">
        <Note mood="sweat">{problem}</Note>
        <label className={glass("pill", "apricot", "save retry")} htmlFor="cam">다시 찍기</label>
        <Link className={glass("pill", "clear", "save")} to="/add">직접 입력</Link>
        {inputs}
      </Page>
    );
  }
  return (
    <Page title="사진으로 등록" tab="camera">
      <div className={reading ? "reading" : ""}>
        <CameraFrame />
      </div>
      <div className="lk"><label htmlFor="album">앨범에서 고르기</label> · <Link to="/add">직접 입력</Link></div>
      <p className="small ctr">상자만 찍어 주세요. 얼굴이나 주소가 나오지 않게요.</p>
      {inputs}
    </Page>
  );
}
