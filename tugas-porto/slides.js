const slides = Array.from(document.querySelectorAll(".slide"));
const picker = document.querySelector("#slide-picker");
const previous = document.querySelector("#previous");
const next = document.querySelector("#next");
const music = document.querySelector("#music");
music.volume = .75;
let synth;

function startAudio() {
  if (!synth && window.AudioContext) synth = new AudioContext();
  if (synth?.state === "suspended") synth.resume().catch(() => {});
  if (music.paused) music.play().catch(() => {});
}
music.play().catch(() => {});
document.addEventListener("pointerdown", startAudio);
document.addEventListener("keydown", startAudio);

function navigationSound() {
  if (synth?.state !== "running") return;
  const tone = synth.createOscillator();
  const gain = synth.createGain();
  tone.frequency.setValueAtTime(680, synth.currentTime);
  tone.frequency.exponentialRampToValueAtTime(260, synth.currentTime + .09);
  gain.gain.setValueAtTime(.045, synth.currentTime);
  gain.gain.exponentialRampToValueAtTime(.001, synth.currentTime + .1);
  tone.connect(gain).connect(synth.destination);
  tone.start();
  tone.stop(synth.currentTime + .1);
}

let glitchTimer;
function scheduleTitleGlitch(slide) {
  clearTimeout(glitchTimer);
  for (const echo of document.querySelectorAll(".title-loop.active")) echo.classList.remove("active");
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const echo = slide.querySelector(".title-loop");
  function pulse() {
    echo.classList.add("active");
    glitchTimer = setTimeout(() => {
      echo.classList.remove("active");
      glitchTimer = setTimeout(pulse, 2000 + Math.random() * 10000);
    }, 2000);
  }
  glitchTimer = setTimeout(pulse, 1500);
}

let current = -1;

function showSlide(index, focus = false) {
  if (index === current) return;
  const previousVideo = slides[current]?.querySelector("video");
  if (previousVideo) {
    previousVideo.pause();
    previousVideo.removeAttribute("src");
    previousVideo.load();
  }
  if (current >= 0) navigationSound();
  current = index;
  slides.forEach((slide, position) => {
    slide.hidden = position !== index;
    slide.classList.toggle("is-entering", position === index);
  });
  const slide = slides[index];
  scheduleTitleGlitch(slide);
  const video = slide.querySelector("video");
  if (video) {
    if (!video.hasAttribute("src")) video.src = video.dataset.src;
    video.muted = true;
    // Native controls remain available when the browser blocks autoplay.
    video.play().catch(() => {});
  }
  picker.value = String(index + 1);

  progress.value = index + 1;
  previous.disabled = index === 0;
  next.disabled = index === slides.length - 1;
  if (focus) slide.querySelector("h2").focus({ preventScroll: true });
}

function followHash(focus = false) {
  const index = slides.findIndex(slide => `#${slide.id}` === location.hash);
  showSlide(Math.max(0, index), focus);
}

function go(index) {
  if (index < 0 || index >= slides.length || index === current) return;
  history.pushState(null, "", `#${slides[index].id}`);
  showSlide(index, true);
}

previous.addEventListener("click", () => go(current - 1));
next.addEventListener("click", () => go(current + 1));
picker.addEventListener("change", () => go(Number(picker.value) - 1));
window.addEventListener("hashchange", () => followHash(true));
document.addEventListener("keydown", event => {
  if (event.defaultPrevented || event.altKey || event.ctrlKey || event.metaKey ||
      event.target.closest("select, video, input, textarea, [contenteditable]")) return;
  const targets = { ArrowLeft: current - 1, ArrowRight: current + 1, Home: 0, End: slides.length - 1 };
  if (Object.hasOwn(targets, event.key)) {
    event.preventDefault();
    go(targets[event.key]);
  }
});
previous.setAttribute("aria-label", "Slide sebelumnya");
next.setAttribute("aria-label", "Slide berikutnya");
document.querySelector("#navigation").hidden = false;
followHash();

const canvas = document.querySelector("#matrix");
const context = canvas.getContext("2d");
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
const alphabet = "0123456789ABCDEF<>:[]";
const cell = 19;
let streams = [];
let timer;


function resizeMatrix() {
  canvas.width = innerWidth;
  canvas.height = innerHeight;
  const rows = Math.ceil(canvas.height / cell);
  streams = Array.from({ length: Math.ceil(canvas.width / cell) }, (_, index) => ({
    x: index * cell,
    head: Math.random() * (rows + 16),
    speed: .24 + Math.random() * .48,
    trail: 5 + Math.floor(Math.random() * 12),
    symbols: Array.from({ length: 32 }, () => alphabet[Math.floor(Math.random() * alphabet.length)]),
  }));
  drawMatrix();
}

function drawMatrix() {
  context.clearRect(0, 0, canvas.width, canvas.height);
  context.font = "14px monospace";
  const rows = Math.ceil(canvas.height / cell);
  for (const stream of streams) {
    const row = Math.floor(stream.head);
    for (let offset = stream.trail; offset >= 0; offset--) {
      const y = (stream.head - offset) * cell;
      if (y < 0 || y > canvas.height + cell) continue;
      context.globalAlpha = .56 * (1 - offset / stream.trail);
      context.fillStyle = offset === 0 ? "#ffadb5" : "#ff4058";
      const glyph = stream.symbols[(row - offset + 32) % 32];
      context.fillText(glyph, stream.x, y);
    }
    stream.head = (stream.head + stream.speed) % (rows + stream.trail);
  }
  context.globalAlpha = 1;
}

function syncMotion() {
  clearInterval(timer);
  if (!document.hidden && !reducedMotion.matches) {
    drawMatrix();
    timer = setInterval(drawMatrix, 42);
  }
}

if (context) {
  resizeMatrix();
  syncMotion();
  window.addEventListener("resize", resizeMatrix);
  reducedMotion.addEventListener("change", () => {
    syncMotion();
  });
  document.addEventListener("visibilitychange", syncMotion);
}

// Display-only network diagnostics; the panel never issues network requests.
const snippets = [
  "nmap / inventory [demo]\nsubnet: 192.0.2.0/24\nfor host in snapshot:\n  if host.online:\n    state = 'reachable'\n  else:\n    state = 'idle'",
  "packet trace [demo]\npeer: 198.51.100.8\nwhile packets_left > 0:\n  if latency > limit:\n    delayed += 1\n  packets_left -= 1",
  "service map [demo]\nnode: 203.0.113.7\nfor port in report:\n  if port.state == 'open':\n    visible += 1\n  else:\n    filtered += 1"
];
const terminal = document.querySelector(".terminal-field pre");
let sequence = 0;
let terminalTimer;
function typePanel() {
  const message = snippets[sequence % snippets.length];
  terminal.dataset.location = sequence % 4;
  terminal.classList.remove("closing");
  let length = 0;
  function typeNext() {
    terminal.textContent = message.slice(0, ++length);
    if (length < message.length) {
      terminalTimer = setTimeout(typeNext, message[length - 1] === "\n" ? 210 : 32);
    } else {
      terminalTimer = setTimeout(() => {
        terminal.classList.add("closing");
        sequence++;
        terminalTimer = setTimeout(typePanel, 460);
      }, 1200);
    }
  }
  typeNext();
}
function syncTerminal() {
  clearTimeout(terminalTimer);
  if (reducedMotion.matches) {
    terminal.classList.remove("closing");
    terminal.textContent = snippets[0];
  } else if (!document.hidden) typePanel();
}
reducedMotion.addEventListener("change", syncTerminal);
document.addEventListener("visibilitychange", syncTerminal);
syncTerminal();

// Each completed original cycle gets one independent 10% chance of an insert.
const portrait = document.querySelector(".identity img[data-intro]");
if (portrait) {
  const originalDuration = 4870;
  const introDuration = 4730;
  let portraitTimer;
  let cycle = 0;
  let introFirst = true;

  let activePortrait = portrait;
  function show(source, duration, callback) {
    const replacement = activePortrait.cloneNode();
    replacement.src = source + "#cycle-" + (++cycle);
    activePortrait.replaceWith(replacement);
    activePortrait = replacement;
    portraitTimer = setTimeout(callback, duration);
  }
  function showOriginal() {
    show(portrait.dataset.original, originalDuration, () => {
      if (Math.random() < .1) show(portrait.dataset.intro, introDuration / 2, showOriginal);
      else showOriginal();
    });
  }
  function startPortrait() {
    clearTimeout(portraitTimer);
    if (document.hidden) return;
    if (introFirst) {
      introFirst = false;
      show(portrait.dataset.intro, introDuration, showOriginal);
    } else {
      showOriginal();
    }
  }
  document.addEventListener("visibilitychange", startPortrait);
  startPortrait();
}
