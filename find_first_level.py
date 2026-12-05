import requests
from bs4 import BeautifulSoup

# https://proxyscrape.com/free-proxy-list
# proxies = [
#     {"http": "132.145.134.230"},
# ]
year = 114
ip = 0

headers = {
    "cookie": "cf_clearance=CrH7TXNPJ9mGhtLxzZz6efnwS5CFjWoqZl6OYmIcCnMiwjo-YvEl2frNpe7kekvcvYCjN9U6liQih14A5VP3eaaGUhew6ULObczPYJ_hnjy5TS3IK8nVZWqoL2SntMNlVW3VxX0eKduKybfxG0s87u4hWaPck5ngXp4a-IeW9u6d2XpBeZzZUiTAFzFUApIMT-GQwv2PcfgvNX-kbh8EjA9AqzeO2L4VVoO4CmkG6DK4DIAs4egs36RazioMsIORh29OqqXJhqMPRmpQ9tYT3vgViRmImrIVvlbbR8UPZXB10bAQfgAz0z12WMQ1XZjUQW4rPUeiKsFmyTbf9Jun5bpGU4MXTO1D36Tw59Q24wxP6XMA-VaY3n1MYt-qGPFMfInPhHy7TOXM9qhHobmettEHTrToo1jIq7iPtyy8YFPziOF0Bu3j5fNaXcBBC-XH; PHPSESSID=jb20e4fi3th5jsjva4tt4i3i57",
    "user-agent": "Mozilla/5.0 (X11; Linux x86_64; rv:160.0) Gecko/20100101 Firefox/160.0",
}

# # 分發
# url = f"https://www.cac.edu.tw/cacportal/apply_his_report/{year}/{year}_entrance_standard/standard_index.php"
# response = requests.get(url, proxies=proxies[ip], headers=headers)
# if response.status_code == 200:
#     soup = BeautifulSoup(response.text, "html.parser")
#     first_level = []
#     first_level_temp = soup.find_all("a")
#     for i in first_level_temp:
#         first_level.append(
#             f"https://www.cac.edu.tw/cacportal/apply_his_report/{year}/{year}_entrance_standard/"
#             + i.get("href")
#         )

#     print(first_level)
# else:
#     print(f"無法訪問網站，狀態碼：{response.status_code}")


# 篩選
url = f"https://www.cac.edu.tw/cacportal/apply_his_report/{year}/{year}_sieve_standard/collegeList.htm"

response = requests.get(url,  headers=headers)
if response.status_code == 200:
    soup = BeautifulSoup(response.text, "html.parser")
    first_level = []
    first_level_temp = soup.find_all("a")
    for i in first_level_temp:
        first_level.append(
            f"https://www.cac.edu.tw/cacportal/apply_his_report/{year}/{year}_sieve_standard/"
            + i.get("href")
        )

    print(first_level)
else:
    print(f"無法訪問網站，狀態碼：{response.status_code}")
