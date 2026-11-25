(async function () {
  const root = document.getElementById("root");
  const video = document.getElementById("clip-video");
  const hookBanner = document.getElementById("hook-banner");
  const hookText = document.getElementById("hook-text");
  const captionBox = document.getElementById("caption-box");
  const handleBadge = document.getElementById("handle-badge");
  const progressFill = document.getElementById("progress-fill");

  let spec = {
    duration: 30,
    hook_line: "WAIT FOR THE ENDING...",
    handle: "@ViralASAP",
    captions: []
  };

  try {
    const res = await fetch("./clip-spec.json");
    if (res.ok) {
      spec = await res.json();
    }
  } catch (_) {
    // Fallback to defaults when previewed standalone
  }

  root.dataset.duration = String(spec.duration || 30);
  hookText.textContent = (spec.hook_line || "").slice(0, 72) || "HIGHLIGHT";
  handleBadge.textContent = spec.handle || "@ViralASAP";
  if (spec.mediaFile) {
    video.src = `./${spec.mediaFile}`;
  }

  function renderAtTime(t) {
    const dur = Math.max(0.1, Number(spec.duration) || video.duration || 30);
    const pct = Math.min(100, Math.max(0, (t / dur) * 100));
    progressFill.style.width = `${pct.toFixed(2)}%`;

    // Show hook banner cleanly for the first 4 seconds
    hookBanner.style.opacity = t <= 4.0 ? "1" : "0";

    const active = (spec.captions || []).find((c) => t >= c.start && t <= c.end);
    if (!active) {
      captionBox.innerHTML = "";
      return;
    }

    const words = String(active.text || "").split(/\s+/).filter(Boolean);
    const span = Math.max(0.2, active.end - active.start);
    const activeIdx = Math.min(
      words.length - 1,
      Math.max(0, Math.floor(((t - active.start) / span) * words.length))
    );
    captionBox.innerHTML = words
      .map((word, idx) => (idx === activeIdx ? `<span class="active-word">${word}</span>` : word))
      .join(" ");
  }

  // Deterministic seek hook compatible with HyperFrames frame stepping
  window.seekTo = function (seconds) {
    const t = Number(seconds) || 0;
    if (Math.abs((video.currentTime || 0) - t) > 0.02) {
      video.currentTime = t;
    }
    renderAtTime(t);
  };

  video.addEventListener("timeupdate", () => renderAtTime(video.currentTime || 0));
  renderAtTime(0);
})();
