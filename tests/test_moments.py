import json
import shutil
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from viral_asap.ingest import ingest_source, parse_subtitle_file
from viral_asap.moments import export_clip_specs, find_viral_moments
from viral_asap.render import render_clip
from viral_asap.voice import apply_voice_mode


class TestMomentsAndPipeline(unittest.TestCase):
    def test_parse_vtt_and_find_viral_moments(self):
        with TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            vtt = tmp_path / "sample.vtt"
            vtt.write_text(
                "WEBVTT\n\n"
                "00:00:00.000 --> 00:00:08.000\n"
                "Hey guys welcome back to the channel.\n\n"
                "00:00:08.000 --> 00:00:18.000\n"
                "Why did 90% of people miss this secret detail in GTA 6?\n\n"
                "00:00:18.000 --> 00:00:34.000\n"
                "Nobody noticed the map coordinates hidden in frame 42, and here is why it changes everything.\n",
                encoding="utf-8",
            )
            segments = parse_subtitle_file(vtt)
            self.assertEqual(len(segments), 3)

            moments = find_viral_moments(segments, video_id="gta6", min_sec=20.0, max_sec=40.0, top_n=2)
            self.assertGreaterEqual(len(moments), 1)
            self.assertGreater(moments[0].score, 0)

    @unittest.skipIf(shutil.which("ffmpeg") is None, "ffmpeg not installed")
    def test_end_to_end_local_ffmpeg_pipeline(self):
        with TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            sample_mp4 = tmp_path / "source.mp4"
            sample_srt = tmp_path / "source.srt"
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-f",
                    "lavfi",
                    "-i",
                    "color=c=navy:s=640x360:d=6",
                    "-f",
                    "lavfi",
                    "-i",
                    "sine=frequency=440:duration=6",
                    "-c:v",
                    "libx264",
                    "-c:a",
                    "aac",
                    str(sample_mp4),
                ],
                check=True,
                capture_output=True,
            )
            sample_srt.write_text(
                "1\n00:00:00,000 --> 00:00:03,000\nNobody noticed this hidden trick!\n\n"
                "2\n00:00:03,000 --> 00:00:06,000\nWait until you see the final result.\n",
                encoding="utf-8",
            )

            ws = tmp_path / "workspace"
            ingest_source(str(sample_mp4), ws, use_whisper_fallback=False)
            specs = export_clip_specs(
                metadata_path=ws / "downloads" / "source" / "metadata.json",
                workspace=ws,
                min_sec=3.0,
                max_sec=10.0,
                top_n=1,
                cut_clips=True,
            )
            self.assertEqual(len(specs), 1)
            spec_path = ws / "clips" / specs[0]["clip_id"] / "spec.json"
            raw_clip = ws / "clips" / specs[0]["clip_id"] / "raw_vertical.mp4"
            self.assertTrue(raw_clip.exists())

            voiced = apply_voice_mode(raw_clip, raw_clip.with_name("voiced.mp4"), mode="original", normalize=True)
            self.assertTrue(voiced.exists())

            spec_data = json.loads(spec_path.read_text(encoding="utf-8"))
            spec_data["voiced_video"] = str(voiced)
            spec_path.write_text(json.dumps(spec_data, indent=2), encoding="utf-8")

            final_mp4 = render_clip(spec_path, ws / "renders" / "final.mp4", engine="ffmpeg")
            self.assertTrue(final_mp4.exists())
            self.assertGreater(final_mp4.stat().st_size, 1000)


if __name__ == "__main__":
    unittest.main()
