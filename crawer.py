import os
import time
import requests
import json
from bs4 import BeautifulSoup
from mun import *
from first_level import *

# 目標網站 URL

def fetch(url, max_retry=3):
    """直連發請求；遇到網路錯誤會等一下再重試"""
    for attempt in range(1, max_retry + 1):
        try:
            return requests.get(url, headers=headers, timeout=10)
        except requests.RequestException as e:
            print(f"  請求失敗（第 {attempt} 次）：{type(e).__name__}")
            if attempt == max_retry:
                raise
            time.sleep(2 * attempt)

headers = {
    "cookie": "cf_clearance=CrH7TXNPJ9mGhtLxzZz6efnwS5CFjWoqZl6OYmIcCnMiwjo-YvEl2frNpe7kekvcvYCjN9U6liQih14A5VP3eaaGUhew6ULObczPYJ_hnjy5TS3IK8nVZWqoL2SntMNlVW3VxX0eKduKybfxG0s87u4hWaPck5ngXp4a-IeW9u6d2XpBeZzZUiTAFzFUApIMT-GQwv2PcfgvNX-kbh8EjA9AqzeO2L4VVoO4CmkG6DK4DIAs4egs36RazioMsIORh29OqqXJhqMPRmpQ9tYT3vgViRmImrIVvlbbR8UPZXB10bAQfgAz0z12WMQ1XZjUQW4rPUeiKsFmyTbf9Jun5bpGU4MXTO1D36Tw59Q24wxP6XMA-VaY3n1MYt-qGPFMfInPhHy7TOXM9qhHobmettEHTrToo1jIq7iPtyy8YFPziOF0Bu3j5fNaXcBBC-XH; PHPSESSID=jb20e4fi3th5jsjva4tt4i3i57",
    "user-agent": "Mozilla/5.0 (X11; Linux x86_64; rv:160.0) Gecko/20100101 Firefox/160.0",
}


year = 114
CAC_BASE = "https://www.cac.edu.tw/cacportal/apply_his_report"
for now in range(1, min(70, len(school_mun_114))):
    print(f"now={now} school_mun_114={school_mun_114[now]}", end="---")
    url = f"https://www.com.tw/cross/university_{school_mun_114[now]}_{year}.html"
    print(url)
    response = fetch(url)

    # 確認請求成功
    if response is not None and response.status_code == 200:
        code = school_mun_114[now]
        outputtitle = []
        output = []
        save_dir = os.path.join("data", f"{year}-schools")
        os.makedirs(save_dir, exist_ok=True)
        path = os.path.join(save_dir, f"{school_mun_114[now]}.json")
        soup = BeautifulSoup(response.text, "html.parser")

        school_name = []
        school_name_temp = soup.find_all("td", {"width": "31%"})
        for i in school_name_temp:
            school_name.append(i.text)

        subject_name = []
        subject_name_temp = soup.find_all(
            "div", {"id": "university_dep_row_height", "align": "left"}
        )

        for i in subject_name_temp:
            subject_name.append(i.text)

        subject_num = []
        subject_num_temp = soup.find_all(
            "div", {"id": "university_dep_row_height", "align": "center"}
        )

        for i in subject_num_temp:
            text = i.text.strip()
            if text.startswith("(") and text.endswith(")"):
                subject_num.append(text[1:-1])

        prospectus = []
        prospectus_temp = soup.find_all("a", {"target": "_blank"})

        for i in prospectus_temp:
            if i.text == "校系分則查詢":
                prospectus.append(i.get("href"))

        cnt = len(subject_name)

        # 第一階篩選標準
        # url = f"https://www.com.tw/cross/check_{subject_num[0]}_NO_1_{year}_0_3.html"
        # response = requests.get(url, proxies=proxies[ip], headers=headers)

        # if response.status_code == 200:
        #     soup = BeautifulSoup(response.text, "html.parser")

        #     first_level = []
        #     first_level_temp = soup.find_all("a", {"target": "_blank"})
        #     for i in first_level_temp:
        #         if i.text == "   第一階篩選標準\n":
        #             first_level.append(i.get("href"))
        #         if i.text == f"\n {year}年分發標準 ":
        #             first_level.append(i.get("href"))

        # else:
        #     print(f"無法訪問網站，狀態碼：{response.status_code}")

        outputtitle.append(
            {
                "年份": str(year),
                "學校代碼": code,
                "學校名稱": school_name[0],
                "第一階篩選標準": f"{CAC_BASE}/{year}/{year}_sieve_standard/report/{code}.htm",
                f"{year}年分發標準": f"{CAC_BASE}/{year}/{year}_entrance_standard/standard_{code}.html",
            }
        )

        for i in range(cnt):
            output.append(
                {
                    "校系名稱": subject_name[i],
                    "校系代碼": subject_num[i],
                    # "校系分則": prospectus[i],
                }
            )

        with open(path, "w", encoding="UTF-8") as f:
            f.write("[\n")

            json.dump(outputtitle[0], f, indent=4, ensure_ascii=False)
            f.write(",\n")

            for i in range(cnt):
                json.dump(output[i], f, indent=4, ensure_ascii=False)
                if i != cnt - 1:
                    f.write(",\n")
            f.write("]")

        print("done!")

    else:
        print(f"無法訪問網站，狀態碼：{response.status_code if response is not None else '無回應'}")
