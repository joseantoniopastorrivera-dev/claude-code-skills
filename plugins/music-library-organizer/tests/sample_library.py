"""Builds a fake music library, so nobody needs real music to try the scripts.

    python sample_library.py <new folder>

Standard library only: the files are real WAV and FLAC audio (noise) and silent MP3.
Artists and titles are invented. The title goes inside each file, near the start.
"""
import hashlib
import random
import shutil
import struct
import sys
from pathlib import Path

RATE = 22050             # 22 kHz mono 16 bit = 353 kbps, above the lossless minimum
SECONDS = 35             # above the 30 s minimum of a track


def noise(seed, seconds: int) -> bytes:
    """16-bit little-endian samples, the same ones for the same seed."""
    return random.Random(seed).randbytes(2 * RATE * seconds)


def save(path: Path, data: bytes) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def make_wav(path: Path, title: str, seed, seconds: int = SECONDS, rate: int = RATE) -> Path:
    audio = noise(seed, seconds)[:2 * rate * seconds]
    text = title.encode() + b"\0" * (2 - len(title.encode()) % 2)
    info = b"INFOINAM" + struct.pack("<I", len(text)) + text
    body = (b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, rate, 2 * rate, 2, 16)
            + b"LIST" + struct.pack("<I", len(info)) + info
            + b"data" + struct.pack("<I", len(audio)) + audio)
    return save(path, b"RIFF" + struct.pack("<I", len(body)) + body)


def crc_table(poly: int, bits: int) -> list:
    table = []
    for value in range(256):
        value <<= bits - 8
        for _ in range(8):
            value = (value << 1) ^ (poly if value >> (bits - 1) else 0)
            value &= (1 << bits) - 1
        table.append(value)
    return table


CRC8, CRC16 = crc_table(0x07, 8), crc_table(0x8005, 16)


def flac_frame(number: int, samples: bytes) -> bytes:
    """One mono 16-bit frame that stores its samples uncompressed (verbatim)."""
    # shortcut: one byte holds numbers below 128 (47 s of audio), code them as UTF-8 for longer files
    header = b"\xff\xf8\x70\x08" + bytes([number]) + struct.pack(">H", len(samples) // 2 - 1)
    crc = 0
    for byte in header:
        crc = CRC8[crc ^ byte]
    swapped = bytearray(samples)                   # FLAC stores big-endian samples
    swapped[0::2], swapped[1::2] = samples[1::2], samples[0::2]
    frame = header + bytes([crc]) + b"\x02" + swapped
    crc = 0
    for byte in frame:
        crc = (crc << 8 & 0xFFFF) ^ CRC16[crc >> 8 ^ byte]
    return frame + struct.pack(">H", crc)


def make_flac(path: Path, artist: str, title: str, seed, seconds: int = SECONDS) -> Path:
    """Same seed = same audio, so the same MD5 in STREAMINFO whatever the tags say."""
    audio, block = noise(seed, seconds), 8192
    info = (struct.pack(">HH", block, block) + bytes(6)
            + (RATE << 44 | 15 << 36 | len(audio) // 2).to_bytes(8, "big")
            + hashlib.md5(audio).digest())
    fields = [f"ARTIST={artist}".encode(), f"TITLE={title}".encode()]
    tags = struct.pack("<II", 0, len(fields)) + b"".join(struct.pack("<I", len(f)) + f for f in fields)
    frames = (flac_frame(i, audio[start:start + 2 * block])
              for i, start in enumerate(range(0, len(audio), 2 * block)))
    return save(path, b"fLaC" + b"\x00" + len(info).to_bytes(3, "big") + info
                + b"\x84" + len(tags).to_bytes(3, "big") + tags + b"".join(frames))


def make_mp3(path: Path, title: str, seconds: int = SECONDS) -> Path:
    """Silence at 128 kbps, 44.1 kHz, with an ID3v2.3 title."""
    text = b"\0" + title.encode("latin-1")
    frame = b"TIT2" + struct.pack(">IH", len(text), 0) + text
    size = bytes(len(frame) >> shift & 0x7F for shift in (21, 14, 7, 0))
    audio = (b"\xff\xfb\x90\xc0" + bytes(413)) * (seconds * 44100 // 1152 + 1)
    return save(path, b"ID3\x03\0\0" + size + frame + audio)


def cut(path: Path, share: float) -> Path:
    """Leaves a half-finished download: the header still promises the full length."""
    data = path.read_bytes()
    return save(path, data[:int(len(data) * share)])


def build(root: Path) -> None:
    """16 files: 9 tracks, 5 extra copies, 1 empty file and 1 half-finished download."""
    january, february = root / "January List", root / "February List"
    session = root / "March Downloads" / "Playlist" / "Hypnotic Session"
    names = ["Nova Kern - Cold Circuit", "Nova Kern - Iron Bloom", "Lumen Drift - Night Engine",
             "Lumen Drift, Kael - Static Garden", "Orbe - Hollow (Rework)", "Orbe - Hollow"]
    for n, name in enumerate(names, 1):
        make_wav(january / f"{n:02d}. {name}.wav", name, n)

    # Exact copies under another track number
    february.mkdir()
    shutil.copy(january / "01. Nova Kern - Cold Circuit.wav", february / "007 - Nova Kern - Cold Circuit.wav")
    shutil.copy(january / "03. Lumen Drift - Night Engine.wav", february / "008 - Lumen Drift - Night Engine.wav")
    basalt = make_wav(february / "009 - Vela Sur - Basalt.wav", "Vela Sur - Basalt", 9)
    session.mkdir(parents=True)
    shutil.copy(basalt, session / "02 - Vela Sur - Basalt.wav")

    # Same track in another format, and same audio under another name
    make_mp3(february / "010 - Orbe - Hollow.mp3", "Orbe - Hollow")
    make_flac(session / "05 - Mira Tal - Fever.flac", "Mira Tal", "Fever", 20)
    make_flac(session / "06 - Mira Tal, Sable Records - Fever Dream.flac", "Mira Tal, Sable Records",
              "Fever Dream", 20)
    make_mp3(session / "07 - Ilo Vant - Low Tide.mp3", "Ilo Vant - Low Tide")

    # Broken downloads
    save(session / "03 - Kito - Empty.wav", b"")
    cut(make_flac(session / "04 - Kito - Half.flac", "Kito", "Half", 21), 0.2)


if __name__ == "__main__":
    if len(sys.argv) != 2 or Path(sys.argv[1]).exists():
        sys.exit("usage: python sample_library.py <folder that does not exist yet>")
    Path(sys.argv[1]).mkdir(parents=True)
    build(Path(sys.argv[1]))
