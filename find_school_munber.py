import re
import requests
from bs4 import BeautifulSoup

<<<<<<< HEAD
year = 114
=======
year = 115
>>>>>>> origin/master
ip = 0

# https://proxyscrape.com/free-proxy-list
# proxies = [
#     {"http": "132.145.134.230"},
# ]
headers = {
<<<<<<< HEAD
    "cookie": "cf_clearance=CrH7TXNPJ9mGhtLxzZz6efnwS5CFjWoqZl6OYmIcCnMiwjo-YvEl2frNpe7kekvcvYCjN9U6liQih14A5VP3eaaGUhew6ULObczPYJ_hnjy5TS3IK8nVZWqoL2SntMNlVW3VxX0eKduKybfxG0s87u4hWaPck5ngXp4a-IeW9u6d2XpBeZzZUiTAFzFUApIMT-GQwv2PcfgvNX-kbh8EjA9AqzeO2L4VVoO4CmkG6DK4DIAs4egs36RazioMsIORh29OqqXJhqMPRmpQ9tYT3vgViRmImrIVvlbbR8UPZXB10bAQfgAz0z12WMQ1XZjUQW4rPUeiKsFmyTbf9Jun5bpGU4MXTO1D36Tw59Q24wxP6XMA-VaY3n1MYt-qGPFMfInPhHy7TOXM9qhHobmettEHTrToo1jIq7iPtyy8YFPziOF0Bu3j5fNaXcBBC-XH; PHPSESSID=jb20e4fi3th5jsjva4tt4i3i57",
    "user-agent": "Mozilla/5.0 (X11; Linux x86_64; rv:160.0) Gecko/20100101 Firefox/160.0",
=======
    "cookie": "cf_clearance=CuivLbcVRzZalB28EgA3Vr6iPIWBsl2WQylXph9-bUK476hR7SRljBp0hegi2oxorU_m4EUiagzBE2aMbM44lQYUlbDwFv6PvdwyIG-XRJPIxDVRjUKSuK7nbgYOzA-0mTI4hlZPHa-TF4AjMAfTlnbID94HJoRC6ycsMzchBn9Tuhn0ksmoy0m50Tig_UwuX4hs-QAH0awDY7K7GT5HdWqxLfLlHEgl0pIWixO7ovTkVIAm2LcN0N-CRY_mp9yLQzr3KxLt8BlIWNP3zsJFZIjbL_yZ1zT3DmpwMYtFiVqrnyqFAoB-QGX5MAqUfWckFqGlX0OzW1gpcywTycT4dwtLfIWdBdgwWpPUfx9Lw7ckcCSeGXXj50Poiz-SnCZfwz4wDfSkelr4jJl2zwVDqsnBKDUt_KoPd1wxFc9AczfneXR3ruZjRqahKuX7kolome9DeGjffcw; PHPSESSID=vjf5cko1u9o6o70aur3lpppaa4",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:160.0) Gecko/20100101 Firefox/160.0",
>>>>>>> origin/master
}

url = f"https://www.com.tw/cross/university_list{year}.html"
response = requests.get(url, headers=headers)

output = []
if response.status_code == 200:
    soup = BeautifulSoup(response.text, "html.parser")
    # 從連結 href（例如 university_001_114.html）取出學校編號，不受文字排版影響
    pattern = re.compile(rf"university_(\d+)_{year}\.html")
    for a in soup.find_all("a", href=pattern):
        num = pattern.search(a["href"]).group(1)
        if num not in output:
            output.append(num)

    print(output)
    print(len(output))

    # os.chdir("C:\Program Files (x86)\code\collage-crawer\data\112-schools")


else:
    print(f"無法訪問網站，狀態碼：{response.status_code}")
