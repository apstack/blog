"""Keep RSS category names valid XML when the plugin emits raw category text."""

import re
from pathlib import Path
from xml.etree import ElementTree
from xml.sax.saxutils import escape

from mkdocs.plugins import event_priority


@event_priority(-100)
def on_post_build(config):
    site_dir = Path(config.site_dir)
    for filename in ("feed_rss_created.xml", "feed_rss_updated.xml"):
        path = site_dir / filename
        source = path.read_text(encoding="utf-8")
        try:
            ElementTree.fromstring(source)
        except ElementTree.ParseError:
            # The current RSS template writes this field without XML escaping.
            # Leave a feed that already parses alone when the plugin fixes it.
            repaired = re.sub(
                r"<category>(.*?)</category>",
                lambda match: f"<category>{escape(match[1])}</category>",
                source,
            )
            ElementTree.fromstring(repaired)
            path.write_text(repaired, encoding="utf-8")
