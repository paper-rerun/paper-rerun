# Drops LaTeX comments and writes the paper body to paper/body.txt, abstract included
# Commented-out text can hold superseded numbers, so it must not reach the claims
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
source = (ROOT / 'paper' / 'src' / 'ppta_sgwb_arxiv.tex').read_text(encoding='utf-8')
source = re.sub(r'(?m)^[ \t]*%.*\n', '', source)
source = re.sub(r'(?<!\\)%.*', '', source)

start = source.index(r'\begin{abstract}')
end = source.find(r'\begin{thebibliography}')
body = source[start:end if end > 0 else None]
(ROOT / 'paper' / 'body.txt').write_text(body, encoding='utf-8')

print(len(body), 'characters')
for match in re.finditer(r'\\(?:sub)*section\*?\{[^}]*\}|\\appendix', body):
	print(match.start(), match.group(0))
