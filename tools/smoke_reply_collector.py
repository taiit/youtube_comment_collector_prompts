import logging
from pathlib import Path

from youtube_collector.browser import BrowserSession
from youtube_collector.models import Video
from youtube_collector.youtube import YouTubeCollector

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
video = Video("Kim cương", 1, "nhygSMM1zgc", "Live smoke target", "https://www.youtube.com/watch?v=nhygSMM1zgc")
with BrowserSession(Path(".browser-profile-smoke-reply"), True, 45_000) as browser:
    collector = YouTubeCollector(browser, 45_000, stable_rounds=2, max_scroll_rounds=3)
    comments, state = collector.collect_comments(video)
    replies = [item for item in comments if item.is_reply]
    print({"comments": len(comments), "replies": len(replies), "parents": sorted({item.parent_comment_id for item in replies}), "state": state})
