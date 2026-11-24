// This file runs in the website's JavaScript world so it can wrap web APIs.
// It neither reads permission results nor sends data to a server.
(() => {
  const REQUEST = "datamirror:request:v1";
  const DECISION = "datamirror:decision:v1";
  const pending = new Map();
  let nextId = 0;

  function ask(kind) {
    const id = `${Date.now()}-${++nextId}`;
    return new Promise((resolve) => {
      pending.set(id, resolve);
      window.dispatchEvent(new CustomEvent(REQUEST, { detail: { id, kind } }));
    });
  }

  window.addEventListener(DECISION, (event) => {
    const { id, decision } = event.detail || {};
    if (!pending.has(id) || !["continue", "skip"].includes(decision)) return;
    pending.get(id)(decision);
    pending.delete(id);
  });

  const geo = navigator.geolocation;
  if (geo && typeof geo.getCurrentPosition === "function") {
    const originalGet = geo.getCurrentPosition.bind(geo);
    geo.getCurrentPosition = function (success, error, options) {
      ask("location").then((decision) => {
        if (decision === "continue") {
          originalGet(success, error, options);
        } else if (typeof error === "function") {
          error({ code: 1, message: "DataMirror에서 위치 요청을 건너뛰었습니다.", PERMISSION_DENIED: 1 });
        }
      });
    };
  }

  if (geo && typeof geo.watchPosition === "function" && typeof geo.clearWatch === "function") {
    const originalWatch = geo.watchPosition.bind(geo);
    const originalClear = geo.clearWatch.bind(geo);
    const watches = new Map();
    let nextWatch = -1;
    geo.watchPosition = function (success, error, options) {
      const id = nextWatch--;
      const state = { cancelled: false, nativeId: null };
      watches.set(id, state);
      ask("location").then((decision) => {
        if (state.cancelled) return;
        if (decision === "continue") {
          state.nativeId = originalWatch(success, error, options);
          if (state.cancelled) originalClear(state.nativeId);
        } else {
          watches.delete(id);
          if (typeof error === "function") {
            error({ code: 1, message: "DataMirror에서 위치 요청을 건너뛰었습니다.", PERMISSION_DENIED: 1 });
          }
        }
      });
      return id;
    };
    geo.clearWatch = function (id) {
      const state = watches.get(id);
      if (!state) return originalClear(id);
      state.cancelled = true;
      if (state.nativeId !== null) originalClear(state.nativeId);
      watches.delete(id);
    };
  }

  if (navigator.mediaDevices?.getUserMedia) {
    const media = navigator.mediaDevices;
    const originalMedia = media.getUserMedia.bind(media);
    media.getUserMedia = function (constraints) {
      const audio = Boolean(constraints?.audio);
      const video = Boolean(constraints?.video);
      // Preserve native validation for empty or invalid constraints.
      if (!audio && !video) return originalMedia(constraints);
      const kind = audio && video ? "camera-microphone" : audio ? "microphone" : "camera";
      return ask(kind).then((decision) => {
        if (decision === "skip") {
          throw new DOMException("DataMirror에서 요청을 건너뛰었습니다.", "NotAllowedError");
        }
        return originalMedia(constraints);
      });
    };
  }

  if (typeof Notification !== "undefined" && typeof Notification.requestPermission === "function") {
    const originalNotification = Notification.requestPermission.bind(Notification);
    Notification.requestPermission = function (callback) {
      const result = ask("notification").then((decision) => {
        if (decision === "skip") return "default";
        return originalNotification();
      });
      if (typeof callback === "function") {
        result.then(callback);
        return undefined;
      }
      return result;
    };
  }
})();
