#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["beautifulsoup4==4.15.0", "click==8.5.1", "httpx==0.29.0"]
# ///
"""Read public Reddit threads, searches and top lists through Redlib mirrors."""

import re
import sys
import time
from collections import deque
from dataclasses import dataclass, field
from urllib.parse import urlencode, urlsplit

import click
import httpx
from bs4 import BeautifulSoup

# Tried in order. Each returned whole threads and subreddit searches to this user agent.
MIRRORS = (
    "https://red.artemislena.eu",
    "https://redlib.hbubli.cc",
    "https://safereddit.com",
    "https://redlib.utilibre.org",
)
USER_AGENT = "curl/8.7.1"
DELAY_SECONDS = 1.0
TIMEOUT_SECONDS = 40.0
THREAD_PATH = re.compile(r"^(/(?:r|u|user)/[^/]+)?/comments/[a-z0-9]+(/[^/]*)?", re.IGNORECASE)
SHARE_PATH = re.compile(r"^/(?:r|u|user)/[^/]+/s/[A-Za-z0-9]+")


# Mirrors rewrite Reddit's own addresses to local paths. The first match wins.
LOCAL_PATHS = (
    ("/preview/external-pre/", "https://external-preview.redd.it/"),
    ("/preview/pre/", "https://preview.redd.it/"),
    ("/img/", "https://i.redd.it/"),
    ("/", "https://www.reddit.com/"),
)


class MirrorError(Exception):
    """A mirror did not return the page that was asked for."""


class NoCommentsError(MirrorError):
    """The post loaded but its comments did not. Holds the post in case every mirror agrees."""

    def __init__(self, thread: "Thread"):
        super().__init__("thread came back without its comments")
        self.thread = thread


@dataclass
class Comment:
    id: str
    parent: str | None
    author: str
    score: str
    body: str


@dataclass
class Thread:
    title: str
    body: str
    score: str
    path: str
    total: str
    comments: dict[str, Comment] = field(default_factory=dict)
    failed_pages: int = 0
    empty_pages: int = 0
    unread_pages: int = 0


class Mirror:
    """One Redlib host, read one page at a time with a pause between pages."""

    def __init__(self, host: str, client: httpx.Client):
        self.host = host
        self.client = client
        self.started = False

    def page(self, path: str) -> tuple[BeautifulSoup, str]:
        if self.started:
            time.sleep(DELAY_SECONDS)
        self.started = True
        try:
            response = self.client.get(self.host + path)
        except httpx.HTTPError as error:
            raise MirrorError(type(error).__name__) from error
        if response.status_code != 200:
            raise MirrorError(f"HTTP {response.status_code}")
        return BeautifulSoup(response.text, "html.parser"), response.url.path


def text_of(node, selector: str) -> str:
    found = node.select_one(selector)
    return found.get_text(" ", strip=True) if found else ""


def score_of(node, selector: str) -> str:
    found = node.select_one(selector)
    if not found:
        return "?"
    title = found.get("title", "")
    return "hidden" if title == "Hidden" else title or found.get_text(" ", strip=True)


def original_address(href: str) -> str:
    for local, original in LOCAL_PATHS:
        if href.startswith(local):
            return original + href.removeprefix(local)
    return href


def body_of(node, selector: str) -> str:
    found = node.select_one(selector)
    if not found:
        return ""
    for link in found.select("a[href]"):
        address = original_address(link["href"])
        if address not in link.get_text():
            link.append(f" ({address})")
    for block in found.select("p, li, pre, blockquote, tr, br, h1, h2, h3, h4, h5, h6"):
        block.insert_before("\n")
        block.insert_after("\n")
    for cell in found.select("td, th"):
        cell.append(" ")
    lines = (line.rstrip() for line in found.get_text().splitlines())
    return "\n".join(line for line in lines if line)


def title_of(node) -> str:
    heading = node.select_one(".post_title")
    if not heading:
        return ""
    for flair in heading.select(".post_flair, .nsfw, .spoiler"):
        flair.extract()
    return heading.get_text(" ", strip=True)


def comments_in(soup: BeautifulSoup) -> list[Comment]:
    found = []
    for node in soup.select("div.comment[id]"):
        parent = node.find_parent("div", class_="comment")
        found.append(
            Comment(
                id=node["id"],
                parent=parent["id"] if parent else None,
                author=text_of(node, ".comment_author") or "[deleted]",
                score=score_of(node, ".comment_score"),
                body=body_of(node, ".comment_body"),
            )
        )
    return found


def more_links(soup: BeautifulSoup) -> list[str]:
    links = [a["href"].split("#")[0] for a in soup.select("a.deeper_replies[href]")]
    return [link for link in links if re.match(r"/[^/]", link)]


def thread_path(url: str) -> str:
    """Turn any Reddit thread or share link into a mirror path without tracking parameters."""
    try:
        parts = urlsplit(url if "://" in url else f"https://{url}")
    except ValueError as error:
        raise click.BadParameter(f"not a link: {url}") from error
    host = (parts.hostname or "").lower()
    path = f"/comments{parts.path}" if host == "redd.it" else parts.path
    is_reddit = host in {"redd.it", "reddit.com"} or host.endswith(".reddit.com")
    match = THREAD_PATH.match(path) or SHARE_PATH.match(path)
    if not is_reddit or not match:
        raise click.BadParameter(f"not a Reddit thread link: {url}")
    return match.group(0).rstrip("/") + "/"


def parse_thread(soup: BeautifulSoup, path: str) -> Thread:
    title = title_of(soup)
    # Mirrors shorten large totals, for example "2.4k comments".
    count = re.search(r"\d[\d.,]*[km]?", text_of(soup, "#comment_count"), re.IGNORECASE)
    if not title or not count:
        raise MirrorError("page has no thread")
    link = soup.select_one("#post_url[href]")
    image = soup.select_one("a.post_media_image[href]")
    parts = [
        original_address(link["href"]) if link else "",
        f"Image: {original_address(image['href'])}" if image else "",
        body_of(soup, ".post_body"),
    ]
    body = "\n".join(filter(None, parts))
    return Thread(title, body, score_of(soup, ".post_score"), path, count[0])


def resolve_share(mirror: Mirror, path: str) -> str:
    """Follow a share link to its thread, which may be shared from a single comment."""
    if not SHARE_PATH.match(path):
        return path
    _, final_path = mirror.page(path)
    match = THREAD_PATH.match(final_path)
    if not match:
        raise MirrorError("share link did not lead to a thread")
    return match.group(0).rstrip("/") + "/"


def read_thread(mirror: Mirror, path: str, sort: str, max_pages: int) -> Thread:
    path = resolve_share(mirror, path)
    soup, final_path = mirror.page(f"{path}?{urlencode({'sort': sort})}")
    thread = parse_thread(soup, final_path)
    queue, seen, pages = deque(), set(), 1
    collect(thread, soup, queue, seen)
    if thread.total != "0" and not thread.comments:
        raise NoCommentsError(thread)
    while queue and pages < max_pages:
        pages += 1
        try:
            soup, final_path = mirror.page(queue.popleft())
            parse_thread(soup, final_path)
        except MirrorError:
            thread.failed_pages += 1
            continue
        known = len(thread.comments), len(seen)
        collect(thread, soup, queue, seen)
        thread.empty_pages += known == (len(thread.comments), len(seen))
    thread.unread_pages = len(queue)
    return thread


def collect(thread: Thread, soup: BeautifulSoup, queue: deque, seen: set[str]) -> None:
    for comment in comments_in(soup):
        thread.comments.setdefault(comment.id, comment)
    for link in more_links(soup):
        if link not in seen:
            seen.add(link)
            queue.append(link)


def read_listing(mirror: Mirror, path: str) -> list[str]:
    soup, _ = mirror.page(path)
    posts = [post for post in soup.select("div.post[id]") if post.select_one("a.post_comments")]
    if not posts and "No results were found" not in soup.get_text():
        raise MirrorError("no posts")
    return [describe_post(post) for post in posts]


def describe_post(post) -> str:
    link = post.select_one("a.post_comments")
    created = post.select_one(".created")
    date = created.get("title", "") if created else ""
    facts = f"{score_of(post, '.post_score')} points, {link.get_text(strip=True)}, {date}"
    return f"{title_of(post)}\n  {facts}\n  https://www.reddit.com{link['href']}"


def stay_on_mirrors(request: httpx.Request) -> None:
    if f"{request.url.scheme}://{request.url.netloc.decode()}" not in MIRRORS:
        raise MirrorError(f"redirected to {request.url.host}")


def first_working(read):
    """Return (host, result) from the first mirror where read(mirror) succeeds."""
    failures, without_comments = [], None
    options = {
        "headers": {"User-Agent": USER_AGENT},
        "timeout": TIMEOUT_SECONDS,
        "follow_redirects": True,
        "event_hooks": {"request": [stay_on_mirrors]},
    }
    with httpx.Client(**options) as client:
        for host in MIRRORS:
            try:
                return host, read(Mirror(host, client))
            except MirrorError as error:
                failures.append(f"{host}: {error}")
                if isinstance(error, NoCommentsError):
                    without_comments = without_comments or (host, error.thread)
    if without_comments:
        print("no mirror returned the comments\n" + "\n".join(failures), file=sys.stderr)
        return without_comments
    raise click.ClickException("every mirror failed\n" + "\n".join(failures))


def render_comments(thread: Thread) -> list[str]:
    children: dict[str | None, list[Comment]] = {}
    for comment in thread.comments.values():
        parent = comment.parent if comment.parent in thread.comments else None
        children.setdefault(parent, []).append(comment)
    lines, stack = [], [(c, 0) for c in reversed(children.get(None, []))]
    while stack:
        comment, depth = stack.pop()
        pad = "  " * depth
        lines.append(f"{pad}[{comment.score}] {comment.author} ({comment.id})")
        lines.extend(f"{pad}  {line}" for line in comment.body.splitlines())
        stack.extend((c, depth + 1) for c in reversed(children.get(comment.id, [])))
    return lines


def render_thread(host: str, thread: Thread) -> str:
    read = f"Read {len(thread.comments)} of {thread.total} comments through {host}"
    gaps = []
    if thread.unread_pages:
        gaps.append(f"{thread.unread_pages} more pages left, raise --max-pages")
    if thread.failed_pages:
        gaps.append(f"{thread.failed_pages} pages failed")
    if thread.empty_pages:
        gaps.append(f"{thread.empty_pages} pages added nothing")
    header = [
        thread.title,
        f"https://www.reddit.com{thread.path}",
        f"{thread.score} points. {'; '.join([read, *gaps])}.",
    ]
    return "\n".join([*header, "", thread.body, "", *render_comments(thread)])


@click.group(help=__doc__)
def cli() -> None:
    # Windows writes redirected output in a legacy code page that has no emoji.
    sys.stdout.reconfigure(encoding="utf-8")


@cli.command()
@click.argument("url")
@click.option(
    "--sort", type=click.Choice(["top", "confidence", "new", "controversial", "old"]), default="top"
)
@click.option("--max-pages", type=click.IntRange(min=1), default=60, show_default=True)
def thread(url: str, sort: str, max_pages: int) -> None:
    """Print a thread with its nested comments, following every "more replies" link."""
    path = thread_path(url)
    click.echo(render_thread(*first_working(lambda mirror: read_thread(mirror, path, sort, max_pages))))


@cli.command()
@click.argument("subreddit")
@click.argument("terms")
@click.option("--sort", type=click.Choice(["relevance", "new", "top", "comments"]), default="relevance")
@click.option("--time", "period", type=click.Choice(["day", "week", "month", "year", "all"]), default="all")
def search(subreddit: str, terms: str, sort: str, period: str) -> None:
    """Search one subreddit. Reddit-wide search through mirrors returns unrelated posts."""
    query = urlencode({"q": terms, "restrict_sr": "on", "sort": sort, "t": period})
    print_listing(f"{subreddit_path(subreddit)}/search?{query}")


@cli.command()
@click.argument("subreddit")
@click.option("--time", "period", type=click.Choice(["day", "week", "month", "year", "all"]), default="week")
def top(subreddit: str, period: str) -> None:
    """List a subreddit's top posts."""
    print_listing(f"{subreddit_path(subreddit)}/top?{urlencode({'t': period})}")


def subreddit_path(name: str) -> str:
    return f"/r/{name.strip('/').removeprefix('r/')}"


def print_listing(path: str) -> None:
    host, posts = first_working(lambda mirror: read_listing(mirror, path))
    click.echo("\n\n".join(posts) or "No posts found.")
    print(f"Read through {host}", file=sys.stderr)


if __name__ == "__main__":
    cli()
