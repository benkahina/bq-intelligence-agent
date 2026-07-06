# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import re
import urllib.request
import xml.etree.ElementTree as ET


def clean_html(html: str) -> str:
    """Helper to convert basic HTML tag structures to Markdown format."""
    text = html
    text = re.sub(r"<h3>(.*?)</h3>", r"### \1\n", text, flags=re.DOTALL)
    text = re.sub(r"<h4>(.*?)</h4>", r"#### \1\n", text, flags=re.DOTALL)
    text = re.sub(r"<p>(.*?)</p>", r"\1\n", text, flags=re.DOTALL)
    text = re.sub(r"<code>(.*?)</code>", r"`\1`", text, flags=re.DOTALL)
    text = re.sub(
        r'<a\s+[^>]*href=["\'](.*?)["\'][^>]*>(.*?)</a>',
        r"[\2](\1)",
        text,
        flags=re.DOTALL,
    )
    # Remove remaining HTML tags
    text = re.sub(r"<[^>]+>", "", text)
    # Unescape common entities
    text = (
        text.replace("&lt;", "<")
        .replace("&gt;", ">")
        .replace("&amp;", "&")
        .replace("&quot;", '"')
    )
    # Collapse multiple newlines
    text = re.sub(r"\n\s*\n", "\n\n", text)
    return text.strip()


def fetch_bigquery_release_notes(limit: int) -> dict:
    """Fetches the latest BigQuery release notes from the Google Cloud RSS feed.

    Args:
        limit: The maximum number of release entries to fetch.

    Returns:
        A dictionary containing the status and the list of fetched release note entries.
    """
    url = "https://cloud.google.com/feeds/bigquery-release-notes.xml"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req) as response:
            content = response.read()

        root = ET.fromstring(content)
        ns = {"atom": "http://www.w3.org/2005/Atom"}

        entries = []
        for entry in root.findall("atom:entry", ns):
            if len(entries) >= limit:
                break

            title = entry.find("atom:title", ns)
            updated = entry.find("atom:updated", ns)
            link_elem = entry.find("atom:link", ns)
            content_elem = entry.find("atom:content", ns)

            title_text = title.text if title is not None else ""
            updated_text = updated.text if updated is not None else ""
            link_text = link_elem.attrib.get("href") if link_elem is not None else ""
            html_content = content_elem.text if content_elem is not None else ""

            cleaned_content = clean_html(html_content)

            entries.append(
                {
                    "title": title_text,
                    "updated": updated_text,
                    "link": link_text,
                    "content": cleaned_content,
                }
            )

        return {"status": "success", "entries_count": len(entries), "entries": entries}
    except Exception as e:
        return {"status": "error", "message": str(e)}
