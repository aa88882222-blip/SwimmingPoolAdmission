#!/usr/bin/env python3
"""Fetch LCSD real-time swimming pool admission figures and write data.json."""
import json
import re
import urllib.request
from datetime import datetime, timezone, timedelta

URL = "http://lcsd-swimming.xports.cn/swimming-pool-page?language=tc"


def clean(cell):
    text = re.sub(r"<[^>]+>", "", cell)
    return re.sub(r"\s+", " ", text).strip()


def to_int(text):
    digits = re.sub(r"[^0-9]", "", text or "")
    return int(digits) if digits else None


def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    pools = []
    district = ""
    for row in re.findall(r"<tr.*?</tr>", html, re.S | re.I):
        cells = [clean(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.S | re.I)]
        if not cells or cells[0] == "地區":
            continue
        if len(cells) == 6:
            district, name, status, capacity, current, available = cells
        elif len(cells) == 5:
            name, status, capacity, current, available = cells
        elif len(cells) == 4:  # closed pool, first in district
            district, name, status = cells[0], cells[1], cells[2]
            capacity = current = available = ""
        elif len(cells) == 3:  # closed pool
            name, status = cells[0], cells[1]
            capacity = current = available = ""
        else:
            continue
        pools.append({
            "district": district,
            "name": name,
            "status": status,
            "capacity": to_int(capacity),
            "current": to_int(current),
            "available": to_int(available),
        })
    if len(pools) < 30:
        raise SystemExit(f"Only parsed {len(pools)} pools, refusing to overwrite data.json")
    hkt = timezone(timedelta(hours=8))
    data = {
        "updated_at": datetime.now(hkt).strftime("%Y-%m-%d %H:%M"),
        "source": "康樂及文化事務署公眾游泳池實時入場人數",
        "pools": pools,
    }
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"Wrote data.json with {len(pools)} pools at {data['updated_at']}")


if __name__ == "__main__":
    main()
