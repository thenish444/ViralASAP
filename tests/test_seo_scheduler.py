import unittest
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo

from viral_asap.scheduler import build_schedule, save_schedule
from viral_asap.seo import generate_seo_package


class TestSeoAndScheduler(unittest.TestCase):
    def test_generate_seo_package_includes_all_platforms_and_campaign_tags(self):
        pkg = generate_seo_package(
            topic="Panchayat Season 4",
            hook_line="Nobody saw this Phulera twist coming!",
            platforms=["youtube", "instagram", "tiktok", "x"],
            required_hashtags=["#WhopClips"],
            required_mentions=["@Creator"],
        )
        self.assertIn("#Shorts", pkg["platforms"]["youtube_shorts"]["title"])
        self.assertIn("#WhopClips", pkg["platforms"]["instagram_reels"]["caption"])
        self.assertIn("@Creator", pkg["platforms"]["tiktok"]["caption"])
        self.assertLessEqual(len(pkg["platforms"]["x"]["post_text"]), 280)

    def test_build_schedule_staggers_four_clips_per_day(self):
        with TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            clips = []
            for i in range(6):
                p = tmp_path / f"clip_{i}.mp4"
                p.write_bytes(b"0")
                clips.append(p)

            start = datetime(2026, 11, 25, 8, 0, tzinfo=ZoneInfo("America/New_York"))
            entries = build_schedule(
                clip_paths=clips,
                per_day=4,
                start_date=start,
                timezone_name="America/New_York",
                campaign_slug="whop-test",
            )
            self.assertEqual(len(entries), 6)
            self.assertTrue(entries[0]["scheduled_at"].startswith("2026-11-25"))
            self.assertTrue(entries[3]["scheduled_at"].startswith("2026-11-25"))
            self.assertTrue(entries[4]["scheduled_at"].startswith("2026-11-26"))

            files = save_schedule(entries, tmp_path / "schedule")
            self.assertTrue(Path(files["schedule_json"]).exists())
            self.assertTrue(Path(files["schedule_md"]).exists())
            self.assertTrue(Path(files["submissions_json"]).exists())


if __name__ == "__main__":
    unittest.main()
