import re
import requests
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

SOURCES = [
    "https://iptv-org.github.io/iptv/categories/sports.m3u",
    "https://iptv-org.github.io/iptv/languages/rus.m3u",
    "https://iptv-org.github.io/iptv/languages/eng.m3u",
    "https://raw.githubusercontent.com/shovo127/IPTV-By-Shovo/main/Sports.m3u",
    "https://raw.githubusercontent.com/Free-TV/IPTV/master/playlist.m3u8"
]

KEYWORDS = [
    "футбол", "football", "soccer", "match", "матч", "setanta", "сетанта",
    "bein", "sky sports", "tnt sports", "eurosport", "dazn", "arena sport",
    "sport 1", "спорт 1", "премьер", "premier", "la liga", "serie a", "bundesliga",
    "espn", "fox sports", "cbs sports", "gol", "super sport", "supersport"
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def clean_channel_name(raw_name):
    name = re.sub(r'\[.*?\]|\(.*?\)|HD|FHD|4K|SD|50fps|60fps', '', raw_name, flags=re.IGNORECASE)
    return " ".join(name.split()).strip()

def fetch_playlists():
    channels = []
    for url in SOURCES:
        try:
            r = requests.get(url, headers=HEADERS, timeout=12)
            if r.status_code == 200:
                lines = r.text.splitlines()
                for i in range(len(lines)):
                    if lines[i].startswith("#EXTINF"):
                        info = lines[i]
                        raw_name = info.split(",")[-1].strip()
                        if any(k in raw_name.lower() for k in KEYWORDS):
                            for j in range(i + 1, min(i + 4, len(lines))):
                                if lines[j].startswith("http"):
                                    stream_url = lines[j].strip()
                                    channels.append((raw_name, stream_url))
                                    break
        except Exception:
            continue
    return channels

def check_stream(item):
    raw_name, url = item
    try:
        with requests.get(url, headers=HEADERS, timeout=5, stream=True) as r:
            if r.status_code == 200:
                content_type = r.headers.get("Content-Type", "").lower()
                if "text/html" in content_type:
                    return None
                chunk = next(r.iter_content(chunk_size=1024), None)
                if chunk and b"<html" not in chunk.lower():
                    return (raw_name, url)
    except Exception:
        pass
    return None

def main():
    raw_channels = fetch_playlists()
    unique_channels = list({item[1]: item for item in raw_channels}.values())

    working = []
    with ThreadPoolExecutor(max_workers=25) as executor:
        for res in executor.map(check_stream, unique_channels):
            if res:
                working.append(res)

    grouped = defaultdict(list)
    for raw_name, url in working:
        base_name = clean_channel_name(raw_name)
        if not base_name:
            base_name = raw_name
        grouped[base_name].append((raw_name, url))

    with open("football.m3u", "w", encoding="utf-8") as f:
        f.write("#EXTM3U\n")
        for base_name in sorted(grouped.keys(), key=lambda s: s.lower()):
            streams = grouped[base_name]
            for idx, (orig_name, url) in enumerate(streams, 1):
                suffix = f" [Резерв {idx}]" if len(streams) > 1 else ""
                f.write(f'#EXTINF:-1 group-title="Football",{base_name}{suffix}\n{url}\n')

if __name__ == "__main__":
    main()
