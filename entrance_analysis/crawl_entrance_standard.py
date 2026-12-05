"""
爬取指定學校 110~115 年「各校系分發標準」(大學申請入學)

資料來源：data/{年份}-schools/{學校代碼}.json 第一筆中的「{年份}年分發標準」網址
輸出：
  data/entrance-standard/{學校代碼}/raw/{年份}.html   ← 原始網頁 (完整保留)
  data/entrance-standard/{學校代碼}/{學校代碼}_entrance_110-115.csv  ← 解析後表格

用法 (在專案根目錄執行)：
  venv/Scripts/python.exe entrance_analysis/crawl_entrance_standard.py [學校代碼]
"""
import csv
import json
import os
import sys
import time

import requests
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YEARS = range(110, 116)
HEADERS = {
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:140.0) Gecko/20100101 Firefox/140.0",
}

# 112、113 年 JSON 內記錄的是舊 CacLink 網址，現在會回 403；
# 甄選會已將歷年資料搬到 apply_his_report，這裡作為備援網址。
FALLBACK_URL = (
    "https://www.cac.edu.tw/cacportal/apply_his_report/{y}/{y}_entrance_standard/standard_{code}.html"
)


def fetch(url, max_retry=3):
    for attempt in range(1, max_retry + 1):
        try:
            r = requests.get(url, headers=HEADERS, timeout=15)
            return r
        except requests.RequestException as e:
            print(f"  請求失敗（第 {attempt} 次）：{type(e).__name__}")
            if attempt == max_retry:
                raise
            time.sleep(2 * attempt)


def get_url(year, code):
    path = os.path.join(ROOT, "data", f"{year}-schools", f"{code}.json")
    with open(path, encoding="utf-8") as f:
        info = json.load(f)[0]
    return info[f"{year}年分發標準"], info["學校名稱"]


def parse(html, year, school_name):
    """把分發標準表格轉成 list[dict]。校系代碼/名稱只出現在第一列，後續列要往下補。"""
    soup = BeautifulSoup(html, "html.parser")
    rows = []
    code = name = ""
    for tr in soup.find_all("tr"):
        tds = [td.get_text(strip=True) for td in tr.find_all("td")]
        if len(tds) != 6:
            continue  # 表頭 (th) 或其他列
        if tds[0]:
            code, name = tds[0], tds[1]
        rows.append({
            "年份": year,
            "學校名稱": school_name,
            "校系代碼": code,
            "校系名稱": name,
            "名額類別": tds[2],
            "術科項目別": tds[3],
            "性別限制": tds[4],
            "分發最低標準": tds[5],
        })
    return rows


def main(code="015"):
    out_dir = os.path.join(ROOT, "data", "entrance-standard", code)
    raw_dir = os.path.join(out_dir, "raw")
    os.makedirs(raw_dir, exist_ok=True)

    all_rows = []
    for year in YEARS:
        url, school_name = get_url(year, code)
        print(f"{year}: {url}")
        r = fetch(url)
        if r.status_code != 200:
            alt = FALLBACK_URL.format(y=year, code=code)
            print(f"  狀態碼 {r.status_code}，改用備援網址 {alt}")
            r = fetch(alt)
        if r.status_code != 200:
            print(f"  仍失敗 ({r.status_code})，跳過 {year}")
            continue

        r.encoding = "utf-8"
        with open(os.path.join(raw_dir, f"{year}.html"), "wb") as f:
            f.write(r.content)  # 原始位元組，不做任何修改

        rows = parse(r.text, year, school_name)
        print(f"  解析 {len(rows)} 列")
        all_rows.extend(rows)
        time.sleep(1)  # 對伺服器客氣一點

    csv_path = os.path.join(out_dir, f"{code}_entrance_110-115.csv")
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
        w.writeheader()
        w.writerows(all_rows)
    print(f"已輸出 {csv_path}（共 {len(all_rows)} 列）")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "015")
