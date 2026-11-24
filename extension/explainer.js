// The interface runs in an isolated content-script world.
(() => {
  const REQUEST = "datamirror:request:v1";
  const DECISION = "datamirror:decision:v1";
  const descriptions = {
    location: {
      icon: "⌖", title: "내 위치를 알고 싶어 해요",
      detail: "허용하면 이 사이트가 지금 내 위치를 사용할 수 있어요. 설정과 정확도에 따라 주변 지역부터 가까운 건물 수준까지 알 수 있습니다.",
      example: "예: 주변 매장 찾기, 현재 위치를 지도에 표시하기"
    },
    camera: {
      icon: "◉", title: "카메라를 사용하려고 해요",
      detail: "허용하면 이 사이트가 카메라 영상을 받을 수 있어요. 영상 통화나 사진 촬영에 쓰일 수 있습니다.",
      example: "예: 화상 회의, QR 코드 스캔"
    },
    microphone: {
      icon: "◖", title: "마이크를 사용하려고 해요",
      detail: "허용하면 이 사이트가 마이크 소리를 받을 수 있어요. 음성 통화나 녹음에 쓰일 수 있습니다.",
      example: "예: 음성 검색, 화상 회의"
    },
    "camera-microphone": {
      icon: "◉", title: "카메라와 마이크를 사용하려고 해요",
      detail: "허용하면 이 사이트가 카메라 영상과 마이크 소리를 받을 수 있어요.",
      example: "예: 화상 회의"
    },
    notification: {
      icon: "◌", title: "알림을 보내려고 해요",
      detail: "허용하면 이 사이트의 새 소식이 Chrome 알림으로 표시될 수 있어요. 사이트를 보고 있지 않을 때도 알림이 올 수 있습니다.",
      example: "예: 새 메시지, 일정 알림"
    }
  };
  const queue = [];
  let showing = false;

  window.addEventListener(REQUEST, (event) => {
    const { id, kind } = event.detail || {};
    if (typeof id !== "string" || !Object.hasOwn(descriptions, kind)) return;
    queue.push({ id, kind });
    showNext();
  });

  function showNext() {
    if (showing || queue.length === 0) return;
    if (!document.documentElement) {
      setTimeout(showNext, 0);
      return;
    }
    showing = true;
    const request = queue.shift();
    const info = descriptions[request.kind];
    const host = location.hostname || "현재 사이트";
    const root = document.createElement("div");
    root.id = "datamirror-explainer-root";
    const shadow = root.attachShadow({ mode: "open" });
    const style = document.createElement("style");
    style.textContent = `
      *, *::before, *::after { box-sizing: border-box; }
      .backdrop { position: fixed; inset: 0; z-index: 2147483647; display: grid; place-items: center; padding: 20px; background: rgba(12, 23, 35, .58); font-family: Arial, "Noto Sans KR", sans-serif; }
      .card { width: min(100%, 440px); border-radius: 24px; padding: 28px; background: #fff; color: #152636; box-shadow: 0 24px 80px rgba(0,0,0,.28); line-height: 1.55; }
      .brand { font-size: 13px; font-weight: 800; letter-spacing: .06em; color: #087f7b; }
      .site { margin: 8px 0 22px; font-size: 13px; color: #536572; overflow-wrap: anywhere; }
      .icon { width: 56px; height: 56px; display: grid; place-items: center; border-radius: 18px; background: #dff5f1; color: #087f7b; font-size: 34px; }
      h2 { margin: 18px 0 12px; font-size: 24px; line-height: 1.35; }
      p { margin: 0 0 12px; font-size: 16px; }
      .example { padding: 12px 14px; border-radius: 12px; background: #f1f6f7; color: #40535e; font-size: 14px; }
      .note { margin: 18px 0; color: #536572; font-size: 13px; }
      .actions { display: flex; gap: 10px; }
      button { flex: 1; min-height: 46px; border-radius: 12px; border: 1px solid #9cb5b6; background: white; color: #17383a; font: 700 14px Arial, "Noto Sans KR", sans-serif; cursor: pointer; }
      button.primary { border-color: #087f7b; background: #087f7b; color: white; }
      button:focus-visible { outline: 3px solid #e5a800; outline-offset: 2px; }
      @media (max-width: 380px) { .card { padding: 20px; } .actions { flex-direction: column; } }
    `;
    const backdrop = element("div", "backdrop");
    backdrop.setAttribute("role", "dialog");
    backdrop.setAttribute("aria-modal", "true");
    backdrop.setAttribute("aria-labelledby", "datamirror-title");
    const card = element("div", "card");
    card.append(element("div", "brand", "DataMirror"));
    card.append(element("div", "site", `${host}의 요청`));
    card.append(element("div", "icon", info.icon));
    const title = element("h2", "", info.title);
    title.id = "datamirror-title";
    card.append(title);
    card.append(element("p", "", info.detail));
    card.append(element("div", "example", info.example));
    card.append(element("div", "note", "‘계속’을 눌러도 권한이 허용되지는 않아요. Chrome에서 최종 선택하거나 기존 사이트 설정이 적용됩니다."));
    const actions = element("div", "actions");
    const skip = element("button", "", "이번 요청 건너뛰기");
    const proceed = element("button", "primary", "Chrome 권한 확인으로 계속");
    actions.append(skip, proceed);
    card.append(actions);
    backdrop.append(card);
    shadow.append(style, backdrop);
    document.documentElement.append(root);
    const finish = (decision) => {
      root.remove();
      window.dispatchEvent(new CustomEvent(DECISION, { detail: { id: request.id, decision } }));
      showing = false;
      showNext();
    };
    skip.addEventListener("click", () => finish("skip"), { once: true });
    proceed.addEventListener("click", () => finish("continue"), { once: true });
    skip.focus();
  }

  function element(tag, className, content) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (content) node.textContent = content;
    return node;
  }
})();
