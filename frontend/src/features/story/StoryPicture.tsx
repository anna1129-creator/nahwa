import { Fragment } from "react";
import type { StoryNode } from "../../api/types";
import { BoxProduct } from "./BoxProduct";

// 만화 글자: 줄바꿈(\n)은 줄을 나누고, ♥ 는 분홍 하트로
export function StoryText({ text }: { text: string }) {
  return (
    <>
      {text.split("\n").map((line, i) => (
        <Fragment key={i}>
          {i > 0 && <br />}
          {line.split("♥").map((part, j) => (
            <Fragment key={j}>{j > 0 && <i>♥</i>}{part}</Fragment>
          ))}
        </Fragment>
      ))}
    </>
  );
}

function Img({ src, w, cls }: { src: string; w: number; cls: string }) {
  return <img className={cls} src={`/static/img/${src}.svg`} width={w} alt="" />;
}

function Many({ nodes }: { nodes: StoryNode[] }) {
  return <>{nodes.map((node, i) => <StoryPicture key={i} node={node} />)}</>;
}

// 서버가 보낸 그림 조각 하나를 그린다. 모양(class)은 story.css 에 있다
export function StoryPicture({ node }: { node: StoryNode }) {
  switch (node.t) {
    case "img":
      return <Img src={node.src} w={node.w} cls={node.cls} />;
    case "actor":
      return (
        <div className={`t-act ${node.cls}`.trim()}>
          {node.say ? <span className="t-say"><StoryText text={node.say} /></span>
            : node.mark ? <span className="t-mark"><StoryText text={node.mark} /></span> : null}
          <Img src={node.src} w={node.w} cls="" />
        </div>
      );
    case "stage":
      return <div className={node.road ? "t-stage road" : "t-stage"}><Many nodes={node.in} /></div>;
    case "col":
      return <div className="t-col"><Many nodes={node.in} /></div>;
    case "mark":
      return <span className="t-mark"><StoryText text={node.text} /></span>;
    case "slip":
      return <div className="t-slip"><StoryText text={node.text} /></div>;
    case "shot":
      return (
        <div className={`t-shot ${node.cls}`.trim()}>
          <s className="a" /><s className="b" /><s className="c" /><s className="d" />
          <Many nodes={node.in} />
        </div>
      );
    case "screen":
      return <div className="t-scr"><h4>{node.title}</h4><Many nodes={node.in} /></div>;
    case "field":
      return <div className={`t-fld ${node.cls}`.trim()}><b>{node.label}</b><StoryText text={node.value} /></div>;
    case "wait":
      return <div className="t-wait">{node.text}</div>;
    case "product":
      return <BoxProduct pao={node.pao} big={node.cls === "big"} />;
  }
}

export function StoryPictures({ nodes }: { nodes: StoryNode[] }) {
  return <Many nodes={nodes} />;
}
