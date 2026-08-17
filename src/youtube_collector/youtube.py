from __future__ import annotations

import logging
import re
from datetime import datetime, timezone
from typing import Callable
from urllib.parse import parse_qs, quote_plus, urlparse

from .browser import BrowserSession
from .models import Comment, Video

LOG = logging.getLogger(__name__)
VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")


def _video_id(url: str) -> str | None:
    parsed = urlparse(url)
    value = parse_qs(parsed.query).get("v", [None])[0]
    return value if value and VIDEO_ID.fullmatch(value) else None


class YouTubeCollector:
    def __init__(self, browser: BrowserSession, timeout_ms: int, stable_rounds: int, max_scroll_rounds: int) -> None:
        self.browser = browser
        self.page = browser.page
        self.timeout_ms = timeout_ms
        self.stable_rounds = stable_rounds
        self.max_scroll_rounds = max_scroll_rounds

    def _reject_access_wall(self) -> None:
        title = self.page.title().lower()
        body = self.page.locator("body").inner_text(timeout=10_000)[:4000].lower()
        markers = ("captcha", "unusual traffic", "sign in to confirm", "đăng nhập để xác nhận")
        if any(marker in title or marker in body for marker in markers):
            raise RuntimeError(f"YouTube access wall detected at {self.page.url}; collector will not bypass it")

    def search(self, keyword: str, top_n: int) -> list[Video]:
        url = f"https://www.youtube.com/results?search_query={quote_plus(keyword)}"
        LOG.info("search_start keyword=%r url=%s", keyword, url)
        self.browser.retry("search_navigation", lambda: self.page.goto(url, wait_until="domcontentloaded"))
        self._reject_access_wall()
        self.page.locator("ytd-video-renderer a#video-title").first.wait_for(state="attached", timeout=self.timeout_ms)
        records: list[Video] = []
        seen: set[str] = set()
        stable = 0
        for _ in range(20):
            nodes = self.page.locator("ytd-video-renderer")
            for i in range(nodes.count()):
                node = nodes.nth(i)
                anchor = node.locator("a#video-title").first
                href = anchor.get_attribute("href") or ""
                vid = _video_id(href)
                if not vid or vid in seen:
                    continue
                seen.add(vid)
                metadata = node.locator("#metadata-line span")
                records.append(Video(
                    keyword=keyword,
                    rank=len(records) + 1,
                    video_id=vid,
                    title=(anchor.get_attribute("title") or anchor.inner_text()).strip(),
                    url=f"https://www.youtube.com/watch?v={vid}",
                    channel=(node.locator("ytd-channel-name").first.inner_text().strip() or None),
                    published_text=metadata.nth(1).inner_text().strip() if metadata.count() > 1 else None,
                    view_count_text=metadata.nth(0).inner_text().strip() if metadata.count() else None,
                ))
                if len(records) >= top_n:
                    LOG.info("search_complete keyword=%r found=%s", keyword, len(records))
                    return records
            before = len(records)
            self.page.mouse.wheel(0, 2400)
            self.page.wait_for_timeout(900)
            stable = stable + 1 if len(records) == before else 0
            if stable >= 3:
                break
        LOG.warning("search_shortfall keyword=%r requested=%s found=%s", keyword, top_n, len(records))
        return records

    def collect_comments(self, video: Video, progress_callback: Callable[[list[Comment]], None] | None = None) -> tuple[list[Comment], dict[str, object]]:
        LOG.info("comments_start video_id=%s url=%s", video.video_id, video.url)
        self.browser.retry("video_navigation", lambda: self.page.goto(video.url, wait_until="domcontentloaded"))
        self._reject_access_wall()
        try:
            comments_section = self.page.locator("ytd-comments#comments")
            comments_section.wait_for(state="attached", timeout=self.timeout_ms)
            comments_section.scroll_into_view_if_needed()
            self.page.wait_for_timeout(2500)
        except Exception as exc:
            body = self.page.locator("body").inner_text()[:6000]
            disabled = any(x in body.lower() for x in ("comments are turned off", "comments are disabled", "bình luận đã bị tắt"))
            if disabled:
                return [], {"status": "comments_disabled", "reason": "YouTube UI reports comments disabled"}
            raise RuntimeError(f"Comment section did not appear for {video.video_id}") from exc

        found: dict[str, Comment] = {}
        stable = 0
        hit_limit = True
        for round_no in range(1, self.max_scroll_rounds + 1):
            self._expand_replies()
            added = self._extract_visible(video, found)
            stable = stable + 1 if added == 0 else 0
            loading = self.page.locator("ytd-continuation-item-renderer tp-yt-paper-spinner[active]").evaluate_all(
                "els => els.some(e => !!(e.offsetWidth || e.offsetHeight || e.getClientRects().length))"
            )
            LOG.info("comments_progress video_id=%s round=%s total=%s added=%s stable=%s loading=%s", video.video_id, round_no, len(found), added, stable, loading)
            if added and progress_callback:
                progress_callback(list(found.values()))
            if stable >= self.stable_rounds and not loading:
                hit_limit = False
                break
            self.page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
            self.page.wait_for_timeout(1200)
        raw_result = list(found.values())
        top_ids = {item.comment_id for item in raw_result if not item.is_reply}
        result = [item for item in raw_result if not item.is_reply or item.parent_comment_id in top_ids]
        orphan_replies = len(raw_result) - len(result)
        if orphan_replies:
            LOG.warning("comments_orphan_replies_dropped video_id=%s count=%s", video.video_id, orphan_replies)
        LOG.info("comments_complete video_id=%s before_dedupe=%s after_dedupe=%s replies=%s", video.video_id, len(result), len(found), sum(x.is_reply for x in result))
        status = "safety_limit" if hit_limit else ("complete" if result else "no_comments_observed")
        reason = "max scroll rounds reached" if hit_limit else None
        if not result:
            count_text = self.page.locator("ytd-comments#comments #count").first.inner_text().strip() if self.page.locator("ytd-comments#comments #count").count() else "unavailable"
            reason = f"No comment records observed; YouTube UI count: {count_text}"
        return result, {"status": status, "reason": reason, "orphan_replies": orphan_replies}

    def _expand_replies(self) -> None:
        buttons = self.page.locator(
            "ytd-comments#comments ytd-comment-replies-renderer "
            "#more-replies-sub-thread button, "
            "ytd-comments#comments ytd-comment-replies-renderer "
            "ytd-continuation-item-renderer button"
        )
        try:
            clicked = buttons.evaluate_all("""
                els => {
                  const visible = els.slice(0, 50).filter(e => !!(e.offsetWidth || e.offsetHeight || e.getClientRects().length));
                  visible.forEach(e => e.click());
                  return visible.length;
                }
            """)
            if clicked:
                LOG.info("reply_expand clicked=%s", clicked)
                self.page.wait_for_timeout(900)
        except Exception as exc:
            LOG.debug("reply_expand_failed error=%r", exc)

    def _extract_visible(self, video: Video, found: dict[str, Comment]) -> int:
        raw = self.page.locator("ytd-comment-thread-renderer").evaluate_all("""
        els => els.filter(root => !root.closest('ytd-comment-replies-renderer')).flatMap(root => {
          const items = [...root.querySelectorAll('ytd-comment-view-model')];
          return items.map(el => {
            const link = el.querySelector('#published-time-text a, a[href*="lc="]');
            const href = link?.href || '';
            let id = ''; try { id = new URL(href).searchParams.get('lc') || ''; } catch (_) {}
            const isReply = items.indexOf(el) > 0;
            let parent = null;
            if (isReply && items[0]) { const a = items[0].querySelector('#published-time-text a, a[href*="lc="]'); try { parent = new URL(a?.href || '').searchParams.get('lc'); } catch (_) {} }
            return {id, parent, isReply, href,
              author: el.querySelector('#author-text, #author-text span')?.textContent?.trim() || null,
              text: el.querySelector('#content-text')?.textContent?.trim() || '',
              likes: el.querySelector('#vote-count-middle')?.textContent?.trim() || null,
              published: link?.textContent?.trim() || null};
          });
        })
        """)
        LOG.info("comments_dom_extract rows=%s replies=%s", len(raw), sum(bool(item.get("isReply")) for item in raw))
        before = len(found)
        now = datetime.now(timezone.utc).isoformat()
        for item in raw:
            cid = item.get("id")
            text = item.get("text", "").strip()
            if not cid or not text:
                continue
            permalink = item.get("href") or f"https://www.youtube.com/watch?v={video.video_id}&lc={cid}"
            found[cid] = Comment(video.video_id, cid, item.get("parent"), item.get("author"), text,
                                 item.get("likes"), item.get("published"), bool(item.get("isReply")),
                                 1 if item.get("isReply") else 0, video.url, permalink, now)
        return len(found) - before
