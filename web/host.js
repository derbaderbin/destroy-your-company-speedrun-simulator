/* Thin host: load wasm, blit the Blood framebuffer, pass input/time/storage/audio. */
(function () {
  const canvas = document.getElementById("game");
  const statusEl = document.getElementById("status");
  const ctx = canvas.getContext("2d", { alpha: false });
  const SAVE_KEY = "dycss-save-v2";
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  let exp = null;
  let handle = 0n;
  let fbPtr = 0;
  let fbBytes = 0;
  let img = null;
  let last = 0;
  let carry = 0;
  let audioCtx = null;
  let running = true;
  let dpr = 1;
  let logicalW = 390;
  let logicalH = 780;

  function setStatus(t) {
    statusEl.textContent = t;
    statusEl.hidden = !t;
  }

  function pixelRatio() {
    const raw = window.devicePixelRatio || 1;
    const n = Math.max(1, Math.min(3, Math.round(raw)));
    return n;
  }

  function logicalSize() {
    const portrait = window.innerHeight >= window.innerWidth;
    if (portrait) {
      const w = Math.max(320, Math.min(430, window.innerWidth));
      const h = Math.max(640, Math.min(860, window.innerHeight));
      return { w, h };
    }
    const w = Math.max(800, Math.min(1100, window.innerWidth));
    const h = Math.max(640, Math.min(760, window.innerHeight - 8));
    return { w, h };
  }

  function fitCanvas() {
    canvas.style.width = logicalW + "px";
    canvas.style.height = logicalH + "px";
  }

  function ensureFb() {
    const w = exp.game_width(handle);
    const h = exp.game_height(handle);
    canvas.width = w;
    canvas.height = h;
    fbBytes = w * h * 4;
    if (fbPtr) exp.blood_free(fbPtr, fbBytes);
    fbPtr = exp.blood_alloc(fbBytes, 16) >>> 0;
    img = ctx.createImageData(w, h);
    fitCanvas();
  }

  function blit() {
    exp.game_fb_ptr_copy(handle, fbPtr, fbBytes);
    img.data.set(new Uint8Array(exp.memory.buffer, fbPtr, fbBytes));
    ctx.putImageData(img, 0, 0);
  }

  function readText(copyFn, cap) {
    const ptr = exp.blood_alloc(cap, 16) >>> 0;
    const n = copyFn(handle, ptr, cap);
    const text = new TextDecoder().decode(new Uint8Array(exp.memory.buffer, ptr, n));
    exp.blood_free(ptr, cap);
    return text;
  }

  function persist() {
    try { localStorage.setItem(SAVE_KEY, readText(exp.game_save_copy, 4096)); } catch (_) {}
  }

  function loadSave() {
    let raw = "";
    try { raw = localStorage.getItem(SAVE_KEY) || ""; } catch (_) {}
    if (!raw) return;
    const bytes = new TextEncoder().encode(raw);
    const ptr = exp.blood_alloc(bytes.length, 16) >>> 0;
    new Uint8Array(exp.memory.buffer, ptr, bytes.length).set(bytes);
    exp.game_load_save(handle, ptr, bytes.length);
    exp.blood_free(ptr, bytes.length);
  }

  function ensureAudio() {
    if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    if (audioCtx.state === "suspended") audioCtx.resume();
  }

  function playSfx() {
    const cap = 12000;
    const ptr = exp.blood_alloc(cap, 16) >>> 0;
    const n = exp.game_sfx_copy(handle, ptr, cap);
    if (n > 0) {
      ensureAudio();
      const samples = n / 2;
      const buf = audioCtx.createBuffer(1, samples, 22050);
      const ch = buf.getChannelData(0);
      const view = new DataView(exp.memory.buffer, ptr, n);
      for (let i = 0; i < samples; i++) ch[i] = view.getInt16(i * 2, true) / 32768;
      const src = audioCtx.createBufferSource();
      src.buffer = buf;
      src.connect(audioCtx.destination);
      src.start();
    }
    exp.blood_free(ptr, cap);
  }

  function canvasPoint(ev) {
    const r = canvas.getBoundingClientRect();
    const x = ((ev.clientX - r.left) / r.width) * canvas.width;
    const y = ((ev.clientY - r.top) / r.height) * canvas.height;
    return { x: x | 0, y: y | 0 };
  }

  function onPointer(kind, ev) {
    if (!exp) return;
    ev.preventDefault();
    canvas.focus();
    const p = canvasPoint(ev);
    exp.game_pointer(handle, kind, p.x, p.y);
    playSfx();
    persist();
    blit();
    if (kind === 2) maybeCopy();
  }

  function maybeCopy() {
    const text = readText(exp.game_result_copy, 4096);
    if (!text) return;
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).catch(function () {});
    }
    setStatus("Result copied.");
  }

  function act(code) {
    exp.game_act(handle, code);
    playSfx();
    persist();
    blit();
    if (code === 8) maybeCopy();
  }

  function onKey(ev) {
    if (!exp || ev.repeat) return;
    const k = ev.key;
    const screen = exp.game_screen(handle);
    if (k === "m" || k === "M") { act(6); ev.preventDefault(); return; }
    if (k === "r" || k === "R") { act(7); ev.preventDefault(); return; }
    if (k === "Escape") { act(5); ev.preventDefault(); return; }
    if (k === " " || k === "Enter") ev.preventDefault();
    if (screen === 0) {
      if (k === "1" || k === "Enter") act(3);
      else if (k === "2") act(1);
      else if (k === "3") act(2);
      else if (k === "a" || k === "A") act(4);
    } else if (screen === 1) {
      if (k === "a" || k === "A" || k === "1") act(10);
      else if (k === "b" || k === "B" || k === "2") act(11);
      else if (k === "c" || k === "C" || k === "3") act(12);
      else if (k === "d" || k === "D" || k === "4") act(13);
      else if (k === " " || k === "Enter") act(20);
    } else if (screen === 2) {
      if (k === "Enter" || k === " ") act(9);
      else if (k === "c" || k === "C") act(8);
    } else if (screen === 3) {
      if (k === "Enter" || k === "Escape") act(5);
    }
  }

  function frame(now) {
    if (!running || !exp) return;
    let dt;
    if (last) {
      dt = Math.min(100, now - last) + carry;
    } else {
      dt = 16;
      carry = 0;
    }
    last = now;
    // game_tick takes whole milliseconds; keep the fraction for the next frame.
    const whole = Math.floor(dt);
    carry = dt - whole;
    exp.game_tick(handle, whole);
    playSfx();
    blit();
    requestAnimationFrame(frame);
  }

  function bootSize() {
    dpr = pixelRatio();
    const size = logicalSize();
    logicalW = size.w;
    logicalH = size.h;
    return { w: size.w * dpr, h: size.h * dpr };
  }

  async function boot() {
    const size = bootSize();
    const res = await fetch("./game.wasm");
    if (!res.ok) throw new Error("wasm missing");
    const bytes = await res.arrayBuffer();
    const { instance } = await WebAssembly.instantiate(bytes, {});
    exp = instance.exports;
    if (exp.__wasm_call_ctors) exp.__wasm_call_ctors();
    handle = exp.game_init(size.w, size.h, reduced ? 1 : 0, (Date.now() & 0xffffffff) >>> 0, dpr);
    loadSave();
    ensureFb();
    blit();
    setStatus("");
    canvas.addEventListener("pointerdown", function (ev) { onPointer(1, ev); });
    canvas.addEventListener("pointerup", function (ev) { onPointer(2, ev); });
    canvas.addEventListener("pointermove", function (ev) { if (ev.buttons) onPointer(0, ev); });
    window.addEventListener("keydown", onKey);
    window.addEventListener("keyup", function (ev) {
      if (!exp) return;
      if (ev.key === " " || ev.key === "Enter") {
        ev.preventDefault();
        act(22);
      }
    });
    window.addEventListener("resize", function () {
      const s = bootSize();
      exp.game_resize(handle, s.w, s.h, dpr);
      ensureFb();
      blit();
    });
    canvas.focus();
    requestAnimationFrame(frame);
  }

  boot().catch(function (err) {
    console.error(err);
    setStatus("Could not load the game.");
  });
})();
