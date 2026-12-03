"""Strip an HTML page to plain text (stdlib only). Usage: html2text.py in.html out.txt"""
import sys
from html.parser import HTMLParser


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self.skip += 1
        if tag in ("p", "div", "br", "h1", "h2", "h3", "h4", "li", "tr", "table", "section"):
            self.parts.append("\n")
        if tag in ("td", "th"):
            self.parts.append(" | ")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript"):
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


extractor = TextExtractor()
with open(sys.argv[1], encoding="utf-8") as handle:
    extractor.feed(handle.read())
text = "".join(extractor.parts)
lines = [" ".join(line.split()) for line in text.splitlines()]
with open(sys.argv[2], "w", encoding="utf-8", newline="\n") as handle:
    handle.write("\n".join(line for line in lines if line))
