import { useRef, useState, type ChangeEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { ApiError } from "../api/client";
import { addCosmetic, readPhoto } from "../api/endpoints";
import type { PhotoRead } from "../api/types";
import { Note } from "../components/Note";
import { Page } from "../components/layout/Page";
import { CosmeticForm } from "../features/cosmetics/CosmeticForm";
import { CameraFrame } from "../features/photo/CameraFrame";
import { PhonePicker } from "../features/photo/PhonePicker";
import { glass } from "../lib/glass";
import { findPao, pickLines, readTextOnPhone, type OcrStep } from "../lib/ocr";

interface PhoneRead {
  state: "reading" | "done" | "fail";
  step: OcrStep;
  percent: number;
  lines: string[];
  pao: number | null;
}

const READING: PhoneRead = { state: "reading", step: "prepare", percent: 0, lines: [], pao: null };

export default function PhotoPage() {
  const navigate = useNavigate();
  const [reading, setReading] = useState(false);
  const [read, setRead] = useState<PhotoRead | null>(null);
  const [problem, setProblem] = useState("");
  const [phone, setPhone] = useState<PhoneRead | null>(null);
  const turn = useRef(0);

  const readOnPhone = (file: File) => {
    const mine = turn.current;
    const still = () => mine === turn.current;
    setPhone(READING);
    readTextOnPhone(file, (step, percent) => still() && setPhone((prev) => (prev ? { ...prev, step, percent } : prev)))
      .then((text) => {
        const lines = pickLines(text);
        const pao = findPao(text);
        if (still()) {
          setPhone({ ...READING, state: lines.length > 0 || pao !== null ? "done" : "fail", lines, pao });
        }
      })
      .catch(() => still() && setPhone({ ...READING, state: "fail" }));
  };

  const choose = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) {
      return;
    }
    turn.current += 1;
    setProblem("");
    setPhone(null);
    setReading(true);
    readPhoto(file)
      .then((answer) => setRead(answer.read))
      .catch((e: Error) => {
        setProblem(e.message);
        if (e instanceof ApiError && (e.status === 503 || e.status === 500)) {
          readOnPhone(file);
        }
      })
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
  if (phone?.state === "done") {
    return (
      <Page title="글자를 골라 주세요" tab="camera">
        <PhonePicker lines={phone.lines} pao={phone.pao} onDone={setRead} />
        {inputs}
      </Page>
    );
  }
  if (phone?.state === "reading") {
    return (
      <Page title="폰에서 읽는 중" tab="camera">
        <div className="reading"><CameraFrame /></div>
        <Note mood="sweat">
          서버가 붐벼서 폰에서 직접 읽고 있어요.<br />
          {phone.step === "prepare" ? "읽을 준비를 하고 있어요. 처음에는 조금 걸려요." : `${phone.percent}% 읽었어요.`}
        </Note>
        <div className="lk"><Link to="/add">기다리지 않고 직접 입력</Link></div>
        {inputs}
      </Page>
    );
  }
  if (problem) {
    return (
      <Page title="잠시만요" tab="camera">
        <Note mood="sweat">{problem}{phone?.state === "fail" && <><br />폰에서도 글자를 찾지 못했어요.</>}</Note>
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
