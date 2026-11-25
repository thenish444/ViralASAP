import unittest
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from viral_asap.campaigns import (
    CampaignBrief,
    list_campaigns,
    save_campaign,
    slugify,
    validate_clip_for_campaign,
)
from viral_asap.trends import score_video_metadata


class TestTrendsAndCampaigns(unittest.TestCase):
    def test_score_video_metadata_ranks_high_velocity_outlier_higher(self):
        now = datetime(2026, 11, 25, tzinfo=timezone.utc)
        viral_outlier = score_video_metadata(
            {
                "id": "v1",
                "title": "GTA 6 Breakdown",
                "view_count": 500_000,
                "like_count": 32_000,
                "comment_count": 2_400,
                "channel_follower_count": 25_000,
                "duration": 720,
                "upload_date": "20261123",
            },
            now=now,
        )
        stale_low_engagement = score_video_metadata(
            {
                "id": "v2",
                "title": "Old Gameplay",
                "view_count": 15_000,
                "like_count": 120,
                "comment_count": 5,
                "channel_follower_count": 800_000,
                "duration": 45,
                "upload_date": "20250101",
            },
            now=now,
        )
        self.assertGreater(viral_outlier.engagement_score, stale_low_engagement.engagement_score)
        self.assertEqual(viral_outlier.outlier_ratio, 20.0)

    def test_campaign_save_list_and_validate(self):
        with TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            brief = CampaignBrief(
                name="MrBeast Feastables Clips",
                slug=slugify("MrBeast Feastables Clips"),
                platform="vyro",
                cpm_usd=3.5,
                required_hashtags=["#Feastables"],
                required_mentions=["@MrBeast"],
            )
            save_campaign(brief, tmp_path)
            loaded = list_campaigns(tmp_path)
            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0].slug, "mrbeast-feastables-clips")

            issues = validate_clip_for_campaign(
                brief,
                duration_sec=32.0,
                caption_text="Insane challenge! #Feastables",
                has_third_party_watermark=True,
            )
            self.assertTrue(any("watermark" in i.lower() for i in issues))
            self.assertTrue(any("@MrBeast" in i for i in issues))


if __name__ == "__main__":
    unittest.main()
