# Print only comment lines (starting with '#') of each chain file plus line counts. No data rows printed
# Usage: python -I headers.py <file> [<file> ...]
import sys

for FilePath in sys.argv[1:]:
	CommentLines = []
	DataLineCount = 0
	BlankLineCount = 0
	FieldCountsSeen = {}
	with open(FilePath, "r", errors="replace") as Handle:
		for Line in Handle:
			Stripped = Line.strip()
			if Stripped.startswith("#"):
				CommentLines.append(Stripped)
			elif Stripped == "":
				BlankLineCount += 1
			else:
				DataLineCount += 1
				FieldCount = len(Stripped.split())
				FieldCountsSeen[FieldCount] = FieldCountsSeen.get(FieldCount, 0) + 1
	print("=" * 20, FilePath)
	print("data_lines", DataLineCount, "blank", BlankLineCount, "comment_lines", len(CommentLines), "fields_per_row", FieldCountsSeen)
	for CommentLine in CommentLines:
		print(CommentLine[:400])
