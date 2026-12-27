"""
PHASE 2 - Duplicate detection (READ ONLY: works on inventory.csv).

Usage:
    python duplicates.py "D:\\Music" [--lang en|es|nl]

Writes next to inventory.csv:
    tracks.csv         -> one row per track: chosen copy + which playlists it was in
    files.csv          -> one row per file: KEEP / EXTRA / REVIEW / BROKEN / TRUNCATED
    to_redownload.csv  -> broken downloads with no good copy anywhere
"""
import csv
import re
import sys
import unicodedata
from collections import defaultdict

from common import LOSSLESS, output_dir, parser
from i18n import t

# Letters that are NOT "letter + accent", so NFKD does not split them: map by hand
SPECIAL_LETTERS = str.maketrans({"ø": "o", "æ": "ae", "œ": "oe", "ß": "ss",
                                 "đ": "d", "ł": "l", "þ": "th", "ı": "i"})

CODEC_QUALITY = {**dict.fromkeys(LOSSLESS, 3), "mp3": 1, "mp4a.40.2": 1}
MAX_GAP = 3              # seconds; a longer gap under one name may be another version


def name_key(file: str) -> str:
    """'149 - Rødhåd - Patient Zero (Original Mix).flac' -> 'rodhadpatientzero'"""
    base = re.sub(r"\.[a-z0-9]+$", "", file.lower())                   # drop extension
    base = re.sub(r"^\s*\d+\s*[.\-_]\s*", "", base)                     # drop track number
    base = re.sub(r"\((explicit|original mix|original|original version)\)", "", base)
    base = base.translate(SPECIAL_LETTERS)                             # ø -> o, ß -> ss
    base = unicodedata.normalize("NFKD", base)                         # å -> a + °, ä -> a + ¨
    base = re.sub("[\u0300-\u036f]", "", base)                         # drop the ¨ ´ ...
    return "".join(c for c in base if c.isalnum() or unicodedata.category(c)[0] == "M")   # any alphabet


# Name parts that tell no artist: track number, disc, vinyl side, "Unknown Artist"
NO_ARTIST = (r"unknown(?: artist)?|various(?: artists)?|v\.?a\.?|(?:artista )?desconocido|varios(?: artistas)?"
             r"|onbekende artiest|diverse artiesten")
PREFIX = re.compile(r"^\s*(?:\d+|(?:cd|dis[ck]o?|side|cara|kant)\s*(?:\d+|[a-h])|[a-h]\d{1,2}|" + NO_ARTIST
                    + r")\s*[.\-–—_]\s*", re.IGNORECASE)
TRACK_NUMBER = re.compile(r"(?:audio)?(?:track|pista|nummer|spoor)\d+")


def words(text: str) -> set:
    return {name_key(word) for word in re.findall(r"\w+", text.replace("_", " "))}


def match_key(row: dict) -> str:
    """Name key that also tells the artist; "" if nothing does ("01 - Intro", "Track 01")."""
    name = row["file"].rsplit(".", 1)[0]
    while (shorter := PREFIX.sub("", name)) != name:
        name = shorter
    artist = "" if re.fullmatch(NO_ARTIST, row["artist"].strip(), re.IGNORECASE) else row["artist"]
    parts = [part for part in re.split(r"[\s_]+[-–—][\s_]+", name) if re.search(r"\w", part)]
    if len(parts) > 1 and not TRACK_NUMBER.fullmatch(name_key(parts[-1])):       # "Artist - Title"
        # Unless the tags name someone else, as in "Intro - Live"
        if not artist or words(artist) <= words(name) or any(words(p) <= words(artist) for p in parts):
            return name_key(name + ".x")                           # name_key drops an extension
    if artist and row["title"] and not TRACK_NUMBER.fullmatch(name_key(row["title"])):
        return "|".join(name_key(text) for text in (artist, row["title"], row["file"]))
    return ""


def same_audio(a: dict, b: dict) -> bool:
    return any(a[field] and a[field] == b[field] for field in ("sha256", "flac_audio_md5"))


class UnionFind:
    """Groups items that are connected, even indirectly."""

    def __init__(self, n):
        self.parent = list(range(n))

    def root(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]   # path compression
            x = self.parent[x]
        return x

    def union(self, a, b):
        self.parent[self.root(a)] = self.root(b)


def num(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def main():
    out = output_dir(parser("Phase 2: find duplicates (read only).").parse_args().root)
    if not (out / "inventory.csv").exists():
        sys.exit(t("no_inventory"))
    with open(out / "inventory.csv", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f, delimiter=";"))

    for row in rows:
        # The playlist is the folder that holds the file (subfolders included)
        row["relative_path"] = row["relative_path"].replace("\\", "/")
        row["playlist"] = row["relative_path"].rsplit("/", 1)[0] if "/" in row["relative_path"] else ""
        row["key"] = match_key(row)
        row["quality"] = CODEC_QUALITY.get(row["codec"], 0)

    # 1) Join files that are the same track by ANY of the 3 signals
    good = [i for i, r in enumerate(rows) if r["status"] == "OK"]
    uf = UnionFind(len(rows))
    for field in ("key", "sha256", "flac_audio_md5"):
        first_with_value = {}
        for i in good:
            value = rows[i][field]
            if not value:
                continue
            if value in first_with_value:
                uf.union(i, first_with_value[value])
            else:
                first_with_value[value] = i

    groups = defaultdict(list)
    for i in good:
        groups[uf.root(i)].append(rows[i])

    # 2) In each group, pick the best copy and flag doubtful cases
    tracks = []
    for n, members in enumerate(groups.values(), 1):
        members.sort(key=lambda r: (r["quality"], num(r["real_kbps"]),
                                    bool(r["artist"]), num(r["size_bytes"])),
                     reverse=True)
        chosen = members[0]
        durations = [num(r["duration_s"]) for r in members]
        keys = {r["key"] for r in members}
        reasons = []
        if max(durations) - min(durations) > MAX_GAP:
            reasons.append(t("reason_duration"))
        if len(keys) > 1:
            reasons.append(t("reason_names"))
        playlists = sorted({r["playlist"] for r in members},
                           key=lambda p: min(r["modified"] for r in members if r["playlist"] == p))
        track_id = f"T{n:04d}"
        for r in members:
            r["track_id"] = track_id
            gap = abs(num(r["duration_s"]) - num(chosen["duration_s"]))
            r["action"] = ("KEEP" if r is chosen else
                           "EXTRA" if same_audio(r, chosen) or gap <= MAX_GAP else "REVIEW")
        tracks.append({
            "track_id": track_id,
            "chosen_file": chosen["relative_path"],
            "codec": chosen["codec"],
            "real_kbps": chosen["real_kbps"],
            "copies": len(members),
            "extra_mb": round(sum(num(r["size_bytes"]) for r in members if r["action"] == "EXTRA") / 1e6, 1),
            "lossy_only": "YES" if chosen["quality"] < 3 else "",
            "doubtful": "; ".join(reasons),
            "playlist_count": len(playlists),
            "playlists_in_order": " -> ".join(playlists),
        })

    # 3) Broken files: is there a good copy of that track somewhere else?
    key_to_id = {r["key"]: r["track_id"] for r in rows if r.get("track_id") and r["key"]}
    for r in rows:
        if r["status"] != "OK":
            r["action"] = r["status"]
            r["track_id"] = key_to_id.get(r["key"], "")

    track_cols = ["track_id", "chosen_file", "codec", "real_kbps", "copies", "extra_mb",
                  "lossy_only", "doubtful", "playlist_count", "playlists_in_order"]
    with open(out / "tracks.csv", "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=track_cols, delimiter=";")
        w.writeheader()
        w.writerows(tracks)
    file_cols = ["track_id", "action", "playlist", "file", "codec", "real_kbps",
                 "duration_s", "size_bytes", "relative_path"]
    with open(out / "files.csv", "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=file_cols, delimiter=";", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    # Broken with NO good copy anywhere = must be downloaded again
    redownload = [r for r in rows if r["status"] != "OK" and not r["track_id"]]
    with open(out / "to_redownload.csv", "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["playlist", "file", "status"], delimiter=";",
                           extrasaction="ignore")
        w.writeheader()
        w.writerows(redownload)

    extras = [r for r in rows if r.get("action") == "EXTRA"]
    print(t("to_redownload", n=len(redownload)))
    print(t("unique_tracks", n=len(tracks)))
    print(t("extra_files", n=len(extras),
            gb=f"{sum(num(r['size_bytes']) for r in extras) / 1e9:.1f}"))
    print(t("doubtful", n=sum(1 for c in tracks if c["doubtful"])))
    print(t("lossy_only", n=sum(1 for c in tracks if c["lossy_only"])))


if __name__ == "__main__":
    main()
