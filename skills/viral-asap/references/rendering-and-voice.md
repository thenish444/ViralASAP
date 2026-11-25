# Rendering Engines (HyperFrames & Remotion) + VoiceStudio Guide

## 1. Audio & Voiceover Modes

Every clip supports **3 explicit audio pipelines** implemented in `src/viral_asap/voice.py`:

1. **`original` (Original Audio As-Is)**
   - Keeps source audio untouched, or applies `--normalize` (`ffmpeg` two-pass `loudnorm` to `-14 LUFS`, true peak `-1.5 dBTP`) so shorts hit platform loudness targets without clipping.
2. **`user-voice` (User's Own Voiceover)**
   - Takes a local `.wav`/`.mp3`/`.m4a` recording from the user.
   - Automatically ducks original video audio (e.g., to `20%` volume with sidechain/volume mixing) or replaces it cleanly (`--duck-bg 0.0` for full voiceover replacement).
3. **`voicestudio` (VoiceStudio Cloned Voiceover / TTS)**
   - Uses local **VoiceStudio** (`voicestudio` CLI / MCP) so users can clone any approved voice sample locally for **$0 API cost**:
     - Clone a voice: `voicestudio voices clone --name "<profile>" --audio sample.wav`
     - List voices: `voicestudio --json voices list`
     - Synthesize narration: `voicestudio speak "<script>" --voice "<profile>" -o vo.wav --overwrite`
   - Optional cloud fallback adapters (ElevenLabs / Gemini TTS / OpenAI) if `ELEVENLABS_API_KEY` or `GEMINI_API_KEY` is configured in `.env`.

## 2. HyperFrames Engine (`engines/hyperframes/`)

**HyperFrames** (`heygen-com/hyperframes`) renders HTML5 + CSS + GSAP compositions deterministically into MP4 at 1080×1920 (30fps):
- Requires Node 22+, FFmpeg, and headless Chrome (`npx hyperframes doctor`).
- Reads `clip-spec.json` (video source, start/end timestamps, hook headline, word/segment captions, watermark/handle, theme accent color).
- Render command:
  ```bash
  npx hyperframes render -c engines/hyperframes/index.html -o workspace/renders/<clip_id>.mp4
  ```

## 3. Remotion Engine (`engines/remotion/`)

**Remotion** (`remotion.dev`) renders React + TypeScript compositions at 1080×1920 (30fps):
- Supports blurred ambient background + sharp foreground 9:16/16:9 framing, animated hook pill, active-word highlighted captions, and progress bar.
- Install once inside `engines/remotion/`: `npm install`
- Render command:
  ```bash
  npx remotion render src/index.ts ViralShort out.mp4 --props=spec.json
  ```

## 4. Fast FFmpeg Fallback

If Node/Chrome rendering isn't desired for rapid batch testing, `--engine ffmpeg` crops to `1080x1920`, burns styled ASS captions, and exports H.264/AAC MP4 immediately.
