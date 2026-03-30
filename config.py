import os

BASE_URL = "https://zwfw.hubei.gov.cn"

ENTRY_PATH = "/webview/bszn/bmsy.html"

# 真实可用：部门信息 + 事项列表
DEPT_INFO_API = "/web/bszn/dept/getDeptInfo.jspc"
ITEM_LIST_API = "/web/bszn/item_project_transaction"

# 详情接口候选（不同时期站点会切换）
DETAIL_API_CANDIDATES = [
    "/web/bszn/item/getDetail",
    "/web/bszn/bszn/getItemDetail.jspc",
    "/web/bszn/bszn/getBsznInfo.jspc",
    "/web/bszn/getBsznDetail.jspc",
]

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Referer": f"{BASE_URL}{ENTRY_PATH}",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9",
}

DEFAULT_DEPARTMENTS = ["11420000MB18032518"]

REQUEST_TIMEOUT = 20
MAX_RETRIES = 3
SLEEP_MIN = 1
SLEEP_MAX = 3

DATA_DIR = "data"
OUTPUT_FILE = os.path.join(DATA_DIR, "hubei_policy_structured.json")
CACHE_DIR = os.path.join(DATA_DIR, ".cache")
PROGRESS_FILE = os.path.join(DATA_DIR, "crawl_progress.json")
FAILED_FILE = os.path.join(DATA_DIR, "failed_records.jsonl")
LOG_FILE = os.path.join(DATA_DIR, "spider_runtime.log")