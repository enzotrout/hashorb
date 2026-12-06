"""Search discovery contract for the static project homepage."""

import json
import re
from pathlib import Path
from xml.etree import ElementTree

SITE = Path(__file__).resolve().parents[1] / "site"
URL = "https://hashorb.com/"


def test_public_search_metadata() -> None:
    head = (SITE / "index.html").read_text(encoding="utf-8").split("</head>")[0]
    description = re.search(r'<meta name="description" content="([^"]+)"', head)
    assert description is not None
    assert 70 <= len(description.group(1)) <= 160
    assert f'<link rel="canonical" href="{URL}"' in head
    assert 'content="index, follow, max-image-preview:large"' in head
    assert "noindex" not in head.lower()
    assert 'property="og:url" content="' + URL + '"' in head
    assert 'name="twitter:card" content="summary"' in head
    data = re.search(r'<script type="application/ld\+json">(.*?)</script>', head)
    assert data is not None
    graph = json.loads(data.group(1))["@graph"]
    assert any(item["@type"] == "SoftwareSourceCode" for item in graph)
    assert (SITE / "favicon.svg").is_file()
    assert (SITE / "favicon.ico").is_file()


def test_public_crawl_policy() -> None:
    robots = (SITE / "robots.txt").read_text(encoding="utf-8")
    assert "User-agent: *" in robots
    assert "Allow: /" in robots
    assert f"Sitemap: {URL}sitemap.xml" in robots
    root = ElementTree.parse(SITE / "sitemap.xml").getroot()
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    assert [node.text for node in root.findall("s:url/s:loc", ns)] == [URL]
