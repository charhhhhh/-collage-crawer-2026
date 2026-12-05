# collage-crawer

uwu

這是一支爬取大學個人申請資料的爬蟲。它從 [www.com.tw](https://www.com.tw/cross/) 抓各校的校系名稱與校系代碼，再附上大學甄選入學委員會（CAC）的「第一階篩選標準」與「分發標準」連結，每間學校存成一個 JSON 檔。

另外附有 [`entrance_analysis/`](entrance_analysis/)：它會依 JSON 裡的連結爬取單一學校 110～115 年的分發標準，再用 pandas 分析並製圖（見下方「分發標準分析」）。

## 檔案說明

| 檔案                    | 功能 |
| ----------------------- | ---- |
| `crawer.py`             | **主程式**。依 `mun.py` 的學校代碼清單逐校請求 `https://www.com.tw/cross/university_{代碼}_{年份}.html`，用 BeautifulSoup 解析出學校名稱、校系名稱、校系代碼，並組出 CAC 的第一階篩選標準與分發標準網址，輸出到 `data/{年份}-schools/{學校代碼}.json`。年份由檔案中的 `year` 變數設定，連線失敗時會自動重試。 |
| `mun.py`                | 資料檔。存放各學年度的學校代碼清單 `school_mun_110` ~ `school_mun_115`，供 `crawer.py`、`make_file.py` 使用。 |
| `first_level.py`        | 資料檔。存放 110、111 學年度 CAC 的網址清單：`分發_110` / `分發_111`（分發標準頁）、`篩選_110` / `篩選_111`（第一階篩選標準頁）。`crawer.py` 會 import 這個檔案，但現在改為直接組網址，實際上沒有用到。 |
| `find_school_munber.py` | 工具腳本。抓取 `https://www.com.tw/cross/university_list{年份}.html`，從連結取出所有學校代碼並印出，用來產生 `mun.py` 裡的清單。 |
| `find_first_level.py`   | 工具腳本。抓取 CAC 的篩選標準學校列表頁（`collegeList.htm`），印出各校第一階篩選標準的網址，用來產生 `first_level.py` 裡的清單（分發標準的部分已註解掉）。 |
| `make_file.py`          | 舊工具腳本。在 `data/111-schools` 底下依學校代碼建立空白 JSON 檔，路徑寫死為 Windows 路徑。現在 `crawer.py` 會自動建立資料夾與檔案，已不需要。 |
| `entrance_analysis/`    | 分發標準爬蟲與 pandas 分析，見下方「分發標準分析」。 |
| `data/`                 | 爬取結果。`110-schools` ~ `115-schools` 各學年度一個資料夾，每校一個 `{學校代碼}.json`；`entrance-standard/` 存放分發標準的原始網頁、表格與圖表。 |
| `.gitignore`            | 忽略 `fcu`、`venv`、`__pycache__/`、`cookie.txt`。 |
| `venv/`                 | Python 3.11 虛擬環境（不納入版控）。 |

## 輸出格式

每個 JSON 是一個陣列，第一個物件是學校資訊，其後每個物件是一個校系：

```json
[
{
    "年份": "115",
    "學校代碼": "015",
    "學校名稱": "逢甲大學",
    "第一階篩選標準": "https://www.cac.edu.tw/cacportal/apply_his_report/115/115_sieve_standard/report/015.htm",
    "115年分發標準": "https://www.cac.edu.tw/cacportal/apply_his_report/115/115_entrance_standard/standard_015.html"
},
{
    "校系名稱": "機械與電腦輔助工程學系",
    "校系代碼": "015012"
}
]
```

## 使用方式

```bash
python -m venv venv
venv\Scripts\activate          # macOS / Linux：source venv/bin/activate
pip install requests beautifulsoup4 pandas matplotlib

# 1.（新學年度時）取得學校代碼，貼進 mun.py
python find_school_munber.py

# 2. 修改 crawer.py 的 year 與使用的清單後執行
python crawer.py
```

## 分發標準分析（entrance_analysis/）

| 檔案 | 功能 |
| ---- | ---- |
| `entrance_analysis/crawl_entrance_standard.py`   | 從 `data/{年份}-schools/{學校代碼}.json` 讀出 110～115 年的「分發標準」網址並爬取。原始網頁原封不動存到 `raw/`，表格解析成 CSV。 |
| `entrance_analysis/analyze_entrance_standard.py` | 用 pandas 讀 CSV，整理成各年總覽與「校系 × 年份」樞紐表，並用 matplotlib 輸出 4 張圖。 |

在專案根目錄執行（學校代碼預設 `015` 逢甲大學，可換成其他代碼）：

```bash
python entrance_analysis/crawl_entrance_standard.py 015
python entrance_analysis/analyze_entrance_standard.py 015
```

輸出到 `data/entrance-standard/{學校代碼}/`：

```
data/entrance-standard/015/
├── raw/110.html ~ 115.html          # 原始網頁（未修改）
├── 015_entrance_110-115.csv          # 解析後的完整表格
├── summary_by_year.csv               # 各年度統計（平均、中位數、最大值、僅正取校系數）
├── pivot_dept_by_year.csv            # 校系 × 年份 的備取遞補名次
└── charts/
    ├── 1_school_trend.png            # 全校備取遞補名次趨勢（中位數／平均）
    ├── 2_heatmap_dept_year.png       # 各校系 × 年份 熱度圖
    ├── 3_change_110_115.png          # 110→115 變化最大的校系
    └── 4_ranking_115.png             # 115 年各校系排名
```

**「分發最低標準」欄位的意思：**

- `備N`：正取生全部處理完後，錄取一路遞補到備取第 N 名。
- `正取`：只錄取到正取生，沒有遞補備取。
- `無`：沒有人分發到這個名額，常見於原住民外加名額。

**解讀時要注意：**

- 分析只看名額類別為「招生」（一般生）的列；原住民、離島外加名額只統計結果分佈。
- 同一個校系代碼在不同年份可能代表不同學系（例如 015042 在 110 年是化工系，112 年是工工系 B 組），所以跨年比較以**校系名稱**對應。名稱中的括號會先去掉，讓「資訊工程學系(APCS組)」和「資訊工程學系APCS組」算成同一個。
- 備取名次會隨招生名額變大，名額多的系自然遞補得比較深，所以名次大小不能直接當成熱門程度比較。

## 注意事項

- www.com.tw 有 Cloudflare 防護，`headers` 裡的 `cf_clearance` / `PHPSESSID` cookie 會過期，要從瀏覽器重新複製。CAC 的分發標準頁不需要 cookie。
- 112、113 年 JSON 裡記錄的是舊的 CacLink 網址，現在會回 403。`crawl_entrance_standard.py` 會自動改抓 `cacportal/apply_his_report/{年}/{年}_entrance_standard/` 的新網址。
- 不要在專案根目錄放名為 `pandas.py` 的檔案，它會蓋掉真正的 pandas 套件，導致 `import pandas` 失敗。
