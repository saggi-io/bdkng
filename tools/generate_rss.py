"""Generate the BDKNG RSS feed from the same data as the rubric pages."""
from datetime import datetime, date
from email.utils import format_datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import json
import re
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1]
news = json.loads((root / "data/news.json").read_text(encoding="utf-8"))
today = datetime.now(ZoneInfo("Europe/Berlin")).date().isoformat()
categories = {"aktuell", "verkehr", "termine", "sport", "genuss", "wichtig", "wetter", "muell"}
items = []
for item in news:
    if not item.get("valid_until") or str(item["valid_until"])[:10] < today:
        continue
    category = next((c for c in item.get("categories", []) if c in categories), None)
    if not category or not re.fullmatch(r"[a-z0-9-]+", item.get("id", "")):
        continue
    time = item.get("zeit", "00:00")
    if not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", str(time)):
        time = "00:00"
    published = datetime.fromisoformat(str(item["checked"])[:10] + "T" + time).replace(tzinfo=ZoneInfo("Europe/Berlin"))
    items.append((published, item, category))
items.sort(key=lambda entry: (entry[0], entry[1]["id"]), reverse=True)

rss = ET.Element("rss", {"version": "2.0", "xmlns:atom": "http://www.w3.org/2005/Atom"})
channel = ET.SubElement(rss, "channel")
def field(parent, name, value, **attributes):
    ET.SubElement(parent, name, attributes).text = value
field(channel, "title", "BDKNG – Bad König kompakt")
field(channel, "link", "https://bdkng.de/")
field(channel, "description", "Aktuelle Meldungen aus Bad König und Umgebung.")
field(channel, "language", "de-de")
ET.SubElement(channel, "atom:link", {"href": "https://raw.githubusercontent.com/saggi-io/bdkng/main/rss.xml", "rel": "self", "type": "application/rss+xml"})
for published, item, category in items[:30]:
    url = f'https://bdkng.de/{category}.html#{item["id"]}'
    entry = ET.SubElement(channel, "item")
    field(entry, "title", item["title"])
    field(entry, "link", url)
    field(entry, "guid", url, isPermaLink="true")
    field(entry, "pubDate", format_datetime(published))
    field(entry, "category", category)
ET.indent(rss, space="  ")
ET.ElementTree(rss).write(root / "rss.xml", encoding="utf-8", xml_declaration=True)
