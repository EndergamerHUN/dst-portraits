import os
import requests

API_URL = "https://dontstarve.wiki.gg/api.php"
OUT_DIR = "dst-portraits"
HEADERS = {
    "User-Agent": "DSTDiscordBotAvatarFetcher/1.0 (personal-server-bot)"
}

# internal_prefab -> Wiki display name
CHARACTERS = {
    "wilson": "Wilson",
    "willow": "Willow",
    "wolfgang": "Wolfgang",
    "wendy": "Wendy",
    "wx78": "WX-78",
    "wickerbottom": "Wickerbottom",
    "woodie": "Woodie",
    "wes": "Wes",
    "waxwell": "Maxwell",
    "wathgrithr": "Wigfrid",
    "webber": "Webber",
    "winona": "Winona",
    "warly": "Warly",
    "wortox": "Wortox",
    "wormwood": "Wormwood",
    "wurt": "Wurt",
    "walter": "Walter",
    "wanda": "Wanda",
    "wonkey": "Wonkey",
}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    # Probe both Portrait and Head naming conventions in one batch (38 titles <= 50 API limit)
    candidates = {}
    for prefab, name in CHARACTERS.items():
        for suffix in ("Portrait", "Head"):
            title = f"File:{name}_{suffix}.png"
            candidates[title] = (prefab, suffix)

    resp = requests.get(
        API_URL,
        params={
            "action": "query",
            "format": "json",
            "prop": "imageinfo",
            "iiprop": "url",
            "titles": "|".join(candidates.keys()),
        },
        headers=HEADERS,
        timeout=15,
    )
    resp.raise_for_status()
    pages = resp.json().get("query", {}).get("pages", {})

    # MediaWiki converts underscores to spaces in returned titles
    found_urls: dict[str, dict[str, str]] = {}
    for page in pages.values():
        if "imageinfo" not in page:
            continue
        norm_title = page["title"].replace(" ", "_")
        if norm_title in candidates:
            prefab, suffix = candidates[norm_title]
            found_urls.setdefault(prefab, {})[suffix] = page["imageinfo"][0]["url"]

    for prefab, name in CHARACTERS.items():
        urls = found_urls.get(prefab, {})
        img_url = urls.get("Portrait") or urls.get("Head")
        if not img_url:
            print(f"[MISS] {name} ({prefab})")
            continue

        img_data = requests.get(img_url, headers=HEADERS, timeout=15).content
        out_path = os.path.join(OUT_DIR, f"{prefab}.png")
        with open(out_path, "wb") as f:
            f.write(img_data)
        print(f"[OK]   {out_path} <- {img_url}")


if __name__ == "__main__":
    main()