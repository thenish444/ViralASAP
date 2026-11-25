import React from "react";
import {
  AbsoluteFill,
  OffthreadVideo,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { ViralShortProps } from "./types";

export const ViralShort: React.FC<ViralShortProps> = ({
  mediaFile,
  hookLine,
  handle,
  captions,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const currentSec = frame / fps;
  const progressPct = Math.min(100, Math.max(0, (frame / Math.max(1, durationInFrames)) * 100));

  const activeCaption = captions.find(
    (c) => currentSec >= c.start && currentSec <= c.end
  );
  const words = activeCaption ? activeCaption.text.split(/\s+/).filter(Boolean) : [];
  const captionSpan = activeCaption
    ? Math.max(0.2, activeCaption.end - activeCaption.start)
    : 1;
  const activeWordIdx = activeCaption
    ? Math.min(
        words.length - 1,
        Math.max(0, Math.floor(((currentSec - activeCaption.start) / captionSpan) * words.length))
      )
    : -1;

  return (
    <AbsoluteFill style={{ backgroundColor: "#07090e", fontFamily: "Inter, sans-serif" }}>
      <OffthreadVideo
        src={staticFile(mediaFile)}
        style={{ width: "100%", height: "100%", objectFit: "cover" }}
      />

      {/* Hook Pill (first 4 seconds) */}
      {currentSec <= 4.0 && hookLine ? (
        <div
          style={{
            position: "absolute",
            top: 150,
            left: 72,
            right: 72,
            display: "flex",
            justifyContent: "center",
          }}
        >
          <div
            style={{
              background: "linear-gradient(135deg, #ff3b5c 0%, #ff8a00 100%)",
              color: "#ffffff",
              fontSize: 40,
              fontWeight: 900,
              padding: "18px 34px",
              borderRadius: 22,
              textAlign: "center",
              textTransform: "uppercase",
              boxShadow: "0 18px 48px rgba(0, 0, 0, 0.5)",
            }}
          >
            {hookLine.slice(0, 72)}
          </div>
        </div>
      ) : null}

      {/* Dynamic Kinetic Captions */}
      {words.length > 0 ? (
        <div
          style={{
            position: "absolute",
            left: 68,
            right: 68,
            bottom: 340,
            textAlign: "center",
            fontSize: 58,
            fontWeight: 900,
            lineHeight: 1.2,
            color: "#ffffff",
            textShadow: "0 6px 0 #000000, 0 14px 36px rgba(0, 0, 0, 0.9)",
          }}
        >
          {words.map((w, idx) => (
            <span
              key={`${idx}-${w}`}
              style={{ color: idx === activeWordIdx ? "#ffe600" : "#ffffff", marginRight: 12 }}
            >
              {w}
            </span>
          ))}
        </div>
      ) : null}

      {/* Handle & Progress Bar */}
      <div
        style={{
          position: "absolute",
          left: 72,
          right: 72,
          bottom: 180,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 20,
        }}
      >
        <div
          style={{
            color: "#ffffff",
            fontSize: 28,
            fontWeight: 700,
            background: "rgba(15, 23, 42, 0.65)",
            border: "1px solid rgba(255, 255, 255, 0.25)",
            padding: "8px 22px",
            borderRadius: 999,
          }}
        >
          {handle || "@ViralASAP"}
        </div>
        <div
          style={{
            width: "100%",
            height: 10,
            borderRadius: 999,
            background: "rgba(255, 255, 255, 0.22)",
            overflow: "hidden",
          }}
        >
          <div
            style={{
              width: `${progressPct}%`,
              height: "100%",
              background: "linear-gradient(90deg, #ff3b5c 0%, #ffe600 100%)",
            }}
          />
        </div>
      </div>
    </AbsoluteFill>
  );
};
