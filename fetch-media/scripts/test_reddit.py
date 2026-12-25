# /// script
# requires-python = ">=3.11"
# dependencies = ["beautifulsoup4==4.15.0", "click==8.5.1", "httpx==0.29.0"]
# ///
"""Offline tests for reddit.py. Run with: uv run fetch-media/scripts/test_reddit.py"""

import sys
import unittest
from pathlib import Path
from unittest import mock

import click
import httpx
from click.testing import CliRunner

sys.path.insert(0, str(Path(__file__).parent))
import reddit

THREAD = "/r/test/comments/abc/a_title/"
URL = f"https://www.reddit.com{THREAD}"


def comment(cid: str, replies: str = "") -> str:
    return (
        f'<div id="{cid}" class="comment"><p class="comment_score" title="5">5</p>'
        f'<a class="comment_author">u/{cid}</a><div class="comment_body"><div class="md">'
        f'<p>text {cid}</p></div></div><blockquote class="replies">{replies}</blockquote></div>'
    )


def more(href: str) -> str:
    return f'<a class="deeper_replies" href="{href}#thread_nav">More replies</a>'


def page(comments: str, total: int) -> str:
    return (
        '<h1 class="post_title"><a class="post_flair">Flair</a> A title</h1>'
        '<div class="post_score" title="42">42</div><div class="post_body"><p>Post text</p></div>'
        f'<p id="comment_count">{total} comments</p>{comments}'
    )


class RedditTest(unittest.TestCase):
    def setUp(self):
        self.pages = {}
        self.requested = []
        client = httpx.Client
        transport = httpx.MockTransport(self.respond)
        for patch in (
            mock.patch.object(reddit, "MIRRORS", ("https://one.test", "https://two.test")),
            mock.patch.object(reddit, "DELAY_SECONDS", 0),
            mock.patch.object(reddit.httpx, "Client", lambda **kw: client(transport=transport, **kw)),
        ):
            patch.start()
            self.addCleanup(patch.stop)

    def respond(self, request):
        key = (request.url.host, request.url.path)
        self.requested.append(key)
        status, body = self.pages.get(key, (503, "down"))
        return httpx.Response(status, text=body)

    def run_cli(self, *args):
        return CliRunner().invoke(reddit.cli, args)

    def test_follows_more_replies_and_keeps_nesting(self):
        self.pages["one.test", THREAD] = 200, page(comment("a", more(f"{THREAD}a/")), 3)
        self.pages["one.test", f"{THREAD}a/"] = 200, page(comment("a", comment("b", comment("c"))), 3)
        output = self.run_cli("thread", URL).output
        self.assertIn("A title\n", output)
        self.assertNotIn("Flair", output)
        self.assertIn("Read 3 of 3 comments through https://one.test.", output)
        self.assertIn("[5] u/a (a)\n  text a\n  [5] u/b (b)\n    text b\n    [5] u/c (c)", output)

    def test_falls_back_when_a_mirror_is_down_or_returns_no_comments(self):
        good = 200, page(comment("a"), 1)
        for bad in [(503, "down"), (200, "<h1>Checking your browser</h1>"), (200, page("", 1))]:
            with self.subTest(bad=bad):
                self.pages = {("one.test", THREAD): bad, ("two.test", THREAD): good}
                self.assertIn("through https://two.test", self.run_cli("thread", URL).output)

    def test_reports_every_failure_when_all_mirrors_fail(self):
        result = self.run_cli("thread", URL)
        self.assertEqual(result.exit_code, 1)
        self.assertIn("https://one.test: HTTP 503", result.output)
        self.assertIn("https://two.test: HTTP 503", result.output)

    def test_reports_missing_pages(self):
        links = more(f"{THREAD}a/") + more(f"{THREAD}b/")
        self.pages["one.test", THREAD] = 200, page(comment("a", links), 9)
        output = self.run_cli("thread", URL, "--max-pages", "2").output
        self.assertIn("Read 1 of 9 comments", output)
        self.assertIn("1 more pages left, raise --max-pages; 1 pages failed.", output)

    def test_does_not_refetch_a_link_it_has_seen(self):
        self.pages["one.test", THREAD] = 200, page(comment("a", more(f"{THREAD}a/")), 2)
        self.pages["one.test", f"{THREAD}a/"] = 200, page(comment("a", more(f"{THREAD}a/")), 2)
        self.run_cli("thread", URL)
        self.assertEqual(len(self.requested), 2)

    def test_thread_with_no_comments_is_valid(self):
        self.pages["one.test", THREAD] = 200, page("", 0)
        self.assertIn("Read 0 of 0 comments", self.run_cli("thread", URL).output)

    def test_thread_links(self):
        cases = {
            f"{URL}?utm_source=share&token=x": THREAD,
            "old.reddit.com/r/test/comments/abc": "/r/test/comments/abc/",
            "https://redd.it/abc": "/comments/abc",
            "https://www.reddit.com/r/test/s/AbC123?x=1": "/r/test/s/AbC123/",
        }
        for url, path in cases.items():
            with self.subTest(url=url):
                self.assertEqual(reddit.thread_path(url), path)
        for url in ("https://notreddit.com/r/test/comments/abc/", "https://www.reddit.com/r/test/"):
            with self.subTest(url=url), self.assertRaises(click.BadParameter):
                reddit.thread_path(url)

    def test_search_prints_original_links(self):
        post = (
            '<div class="post" id="abc"><span class="created" title="Dec 24 2026"></span>'
            '<h2 class="post_title">A title</h2><div class="post_score" title="42"></div>'
            f'<a class="post_comments" href="{THREAD}">3 comments</a></div>'
        )
        self.pages["one.test", "/r/test/search"] = 200, post
        output = self.run_cli("search", "r/test", "some words").output
        self.assertIn(f"A title\n  42 points, 3 comments, Dec 24 2026\n  {URL}", output)


if __name__ == "__main__":
    unittest.main()
