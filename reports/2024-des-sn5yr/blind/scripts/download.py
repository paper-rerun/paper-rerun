# Download the 5_COSMOLOGY files at a pinned commit and check each against its git blob sha1
# Usage: python -I download.py <tree_json> <commit_sha> <dest_dir> [path_prefix_filter ...]
import hashlib
import json
import os
import sys
import urllib.request

TreeJsonPath = sys.argv[1]
CommitSha = sys.argv[2]
DestDir = sys.argv[3]
PathFilters = sys.argv[4:] or ["5_COSMOLOGY/"]


def GitBlobSha1(FileBytes):
	Header = ("blob %d\0" % len(FileBytes)).encode()
	return hashlib.sha1(Header + FileBytes).hexdigest()


TreeEntries = json.load(open(TreeJsonPath))["tree"]
for Entry in TreeEntries:
	if Entry["type"] != "blob":
		continue
	if not any(Entry["path"].startswith(Prefix) for Prefix in PathFilters):
		continue
	if Entry["path"].endswith(".DS_Store"):
		continue
	LocalPath = os.path.join(DestDir, Entry["path"])
	os.makedirs(os.path.dirname(LocalPath), exist_ok=True)
	# Skip what is already there and verified
	if os.path.exists(LocalPath):
		if GitBlobSha1(open(LocalPath, "rb").read()) == Entry["sha"]:
			print("OK (cached)", Entry["sha"], Entry["path"])
			continue
	Url = "https://raw.githubusercontent.com/des-science/DES-SN5YR/%s/%s" % (CommitSha, Entry["path"])
	Request = urllib.request.Request(Url, headers={"User-Agent": "paper-check/1.0"})
	with urllib.request.urlopen(Request, timeout=300) as Response:
		FileBytes = Response.read()
	ComputedSha = GitBlobSha1(FileBytes)
	Status = "OK" if ComputedSha == Entry["sha"] else "MISMATCH"
	open(LocalPath, "wb").write(FileBytes)
	print(Status, Entry["sha"], ComputedSha, len(FileBytes), Entry["path"])
	sys.stdout.flush()
