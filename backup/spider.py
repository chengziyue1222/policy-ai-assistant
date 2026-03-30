import json
import logging
import os
import re
from typing import Any

import requests
from bs4 import BeautifulSoup

from config import (
    BASE_URL,
    CACHE_DIR,
    DATA_DIR,
    DEFAULT_DEPARTMENTS,
    DEPT_INFO_API,
    DETAIL_API_CANDIDATES,
    ENTRY_PATH,
    FAILED_FILE,
    HEADERS,
    ITEM_LIST_API,
    LOG_FILE,
    OUTPUT_FILE,
    PROGRESS_FILE,
    REQUEST_TIMEOUT,
    SLEEP_MAX,
    SLEEP_MIN,
)
from utils import retry_request, sleep_random

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
except Exception:
    webdriver = None
    Options = None


class HubeiPolicySpider:
    def __init__(self, departments: list[str] | None = None, output_file: str | None = None) -> None:
        self.departments = departments or DEFAULT_DEPARTMENTS
        self.output_file = output_file or OUTPUT_FILE

        os.makedirs(DATA_DIR, exist_ok=True)
        os.makedirs(CACHE_DIR, exist_ok=True)

        self.session = requests.Session()
        self.session.headers.update(HEADERS)

        self.logger = self._logger()
        self.progress = self._load_json(PROGRESS_FILE, {"done_item_codes": [], "departments_done": {}})

    def _logger(self) -> logging.Logger:
        logger = logging.getLogger("hubei_policy_spider")
        if logger.handlers:
            return logger
        logger.setLevel(logging.INFO)
        fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")

        fh = logging.FileHandler(LOG_FILE, encoding="utf-8")
        sh = logging.StreamHandler()
        fh.setFormatter(fmt)
        sh.setFormatter(fmt)

        logger.addHandler(fh)
        logger.addHandler(sh)
        return logger

    @staticmethod
    def _load_json(path: str, default: Any) -> Any:
        if not os.path.exists(path):
            return default
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    @staticmethod
    def _save_json(path: str, data: Any) -> None:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _cache_path(self, item_code: str) -> str:
        safe = re.sub(r"[^a-zA-Z0-9_-]", "_", item_code)
        return os.path.join(CACHE_DIR, f"{safe}.json")

    @retry_request
    def _post_form_json(self, url: str, data: dict[str, Any]) -> Any:
        # 关键：这个站多数接口吃 form-urlencoded，不是 json body
        resp = self.session.post(url, data=data, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        return resp.json()

    @retry_request
    def _get_json(self, url: str, params: dict[str, Any] | None = None) -> Any:
        resp = self.session.get(url, params=params, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        return resp.json()

    def _get_dept_context(self, department: str) -> dict[str, str]:
        url = f"{BASE_URL}{DEPT_INFO_API}"
        payload = {"code": department}
        try:
            res = self._post_form_json(url, payload)
            if res.get("code") == 1 and isinstance(res.get("data"), list) and res["data"]:
                d = res["data"][0]
                return {
                    "orgCode": str(d.get("CODE") or department),
                    "regionCode": str(d.get("REGION_CODE") or ""),
                    "areaGrade": str(d.get("REGION_GRADE") or ""),
                    "deptName": str(d.get("NAME") or ""),
                }
        except Exception as e:
            self.logger.warning(f"getDeptInfo 失败 department={department}: {e}")

        # 兜底（省级常见）
        return {
            "orgCode": department,
            "regionCode": "420000000000",
            "areaGrade": "2",
            "deptName": "",
        }

    def get_item_list(self, department: str) -> list[dict[str, str]]:
        self.logger.info(f"开始获取事项列表 department={department}")

        ctx = self._get_dept_context(department)
        self.logger.info(
            f"部门上下文 orgCode={ctx['orgCode']} regionCode={ctx['regionCode']} areaGrade={ctx['areaGrade']}"
        )

        out: list[dict[str, str]] = []
        seen: set[str] = set()

        page = 1
        page_size = 20
        list_url = f"{BASE_URL}{ITEM_LIST_API}"

        while True:
            form = {
                "orgCode": ctx["orgCode"],
                "taskType": "01,05,08,07,09,10,20",
                "regionCode": ctx["regionCode"],
                "areaGrade": ctx["areaGrade"],
                "currentPage": page,
                "pageSize": page_size,
                "onlyLocalLevel": "1",
                "onlyGrfRSearch": "0",
                "isOnline": "",
            }

            try:
                data = self._post_form_json(list_url, form)
            except Exception as e:
                self.logger.error(f"事项列表请求失败 page={page}: {e}")
                break

            if str(data.get("code")) != "1":
                self.logger.warning(f"事项列表返回异常 code={data.get('code')} msg={data.get('msg')}")
                break

            rows = (((data.get("data") or {}).get("records")) or [])
            if not rows:
                break

            for row in rows:
                item_code = str(
                    row.get("TRANSACTCODE")
                    or row.get("transactCode")
                    or row.get("TASKCODE")
                    or row.get("taskCode")
                    or ""
                ).strip()
                item_name = str(
                    row.get("TASKNAME")
                    or row.get("taskName")
                    or row.get("TRANSACTNAME")
                    or row.get("transactName")
                    or ""
                ).strip()
                if not item_code or item_code in seen:
                    continue
                seen.add(item_code)
                out.append(
                    {
                        "itemName": item_name,
                        "itemCode": item_code,
                        "department": department,
                    }
                )

            total = ((data.get("data") or {}).get("total")) or 0
            self.logger.info(f"page={page} 获取 {len(rows)} 条，累计 {len(out)} 条，total={total}")

            if len(rows) < page_size:
                break

            page += 1
            sleep_random(SLEEP_MIN, SLEEP_MAX)

        self.logger.info(f"department={department} 事项总数={len(out)}")
        return out

    def _try_detail_api(self, item_code: str, department: str) -> dict[str, Any]:
        for api in DETAIL_API_CANDIDATES:
            url = f"{BASE_URL}{api}"

            # 先 POST form
            post_payloads = [
                {"itemCode": item_code, "department": department},
                {"transactCode": item_code, "department": department},
                {"itemCode": item_code},
                {"transactCode": item_code},
            ]

            for p in post_payloads:
                try:
                    res = self._post_form_json(url, p)
                    if isinstance(res, dict):
                        if isinstance(res.get("data"), dict):
                            return res["data"]
                        if isinstance(res.get("result"), dict):
                            return res["result"]
                        if res:
                            return res
                except Exception:
                    pass

            # 再 GET
            for p in post_payloads:
                try:
                    res = self._get_json(url, p)
                    if isinstance(res, dict):
                        if isinstance(res.get("data"), dict):
                            return res["data"]
                        if isinstance(res.get("result"), dict):
                            return res["result"]
                        if res:
                            return res
                except Exception:
                    pass

        return {}

    def _selenium_fallback(self, item_code: str, department: str) -> dict[str, Any]:
        if webdriver is None or Options is None:
            self.logger.warning("Selenium 不可用，跳过兜底")
            return {}

        opts = Options()
        opts.add_argument("--headless=new")
        opts.add_argument("--disable-gpu")
        opts.add_argument("--no-sandbox")

        driver = None
        try:
            driver = webdriver.Chrome(options=opts)
            driver.get(f"{BASE_URL}{ENTRY_PATH}?department={department}")
            sleep_random(SLEEP_MIN, SLEEP_MAX)
            driver.get(f"{BASE_URL}/webview/bszn/bsznpage.html?transactCode={item_code}")
            sleep_random(SLEEP_MIN, SLEEP_MAX)

            source = driver.page_source
            text = BeautifulSoup(source, "html.parser").get_text("\n", strip=True)

            return {
                "itemCode": item_code,
                "pageSource": source,
                "fallbackText": text,
            }
        except Exception as e:
            self.logger.warning(f"Selenium兜底失败 itemCode={item_code}: {e}")
            return {}
        finally:
            if driver:
                driver.quit()

    def get_detail(self, item_code: str, department: str) -> dict[str, Any]:
        cache_file = self._cache_path(item_code)
        if os.path.exists(cache_file):
            self.logger.info(f"缓存命中 itemCode={item_code}")
            return self._load_json(cache_file, {})

        detail = self._try_detail_api(item_code, department)
        if not detail:
            self.logger.warning(f"详情接口失败，启用Selenium兜底 itemCode={item_code}")
            detail = self._selenium_fallback(item_code, department)

        if detail:
            self._save_json(cache_file, detail)
        return detail

    @staticmethod
    def _clean_text(v: Any) -> str:
        if v is None:
            return ""
        txt = BeautifulSoup(str(v), "html.parser").get_text("\n", strip=True)
        txt = re.sub(r"\s+", " ", txt).strip()
        return txt

    def _collect(self, node: Any, keys: list[str], out: list[str]) -> None:
        if isinstance(node, dict):
            for k, v in node.items():
                k_lower = str(k).lower()
                if any(key in k_lower for key in keys):
                    if isinstance(v, list):
                        for i in v:
                            t = self._clean_text(i)
                            if t:
                                out.append(t)
                    else:
                        t = self._clean_text(v)
                        if t:
                            out.append(t)
                self._collect(v, keys, out)
        elif isinstance(node, list):
            for i in node:
                self._collect(i, keys, out)

    def _extract_field(self, detail: dict[str, Any], keys: list[str]) -> list[str]:
        vals: list[str] = []
        self._collect(detail, keys, vals)

        # fallbackText 兜底关键词抽取
        if not vals and detail.get("fallbackText"):
            lines = str(detail["fallbackText"]).splitlines()
            for ln in lines:
                s = self._clean_text(ln)
                if s and any(k in s.lower() for k in keys):
                    vals.append(s)

        uniq = []
        seen = set()
        for v in vals:
            if v and v not in seen:
                seen.add(v)
                uniq.append(v)
        return uniq

    def parse_data(self, detail: dict[str, Any], department: str) -> dict[str, Any]:
        title = self._clean_text(
            detail.get("itemName")
            or detail.get("name")
            or detail.get("title")
            or detail.get("taskName")
            or detail.get("transactName")
            or ""
        )

        conditions = self._extract_field(detail, ["condition", "条件", "requirement", "资格"])
        materials = self._extract_field(detail, ["material", "材料", "document", "附件"])
        process = self._extract_field(detail, ["process", "流程", "step", "环节"])
        legal_basis = self._extract_field(detail, ["legal", "law", "basis", "依据", "法规"])

        return {
            "title": title,
            "department": department,
            "conditions": [x for x in conditions if x],
            "materials": [x for x in materials if x],
            "process": [x for x in process if x],
            "legal_basis": [x for x in legal_basis if x],
        }

    def run(self, selected_item_codes: list[str] | None = None) -> list[dict[str, Any]]:
        selected = set(selected_item_codes or [])
        done = set(self.progress.get("done_item_codes", []))
        records = self._load_json(self.output_file, [])
        known = {str(r.get("itemCode")) for r in records if r.get("itemCode")}

        for dep in self.departments:
            if self.progress.get("departments_done", {}).get(dep) and not selected:
                self.logger.info(f"department={dep} 已完成，跳过")
                continue

            items = self.get_item_list(dep)
            if selected:
                items = [x for x in items if x["itemCode"] in selected]

            self.logger.info(f"department={dep} 待抓取 {len(items)} 条")

            for i, item in enumerate(items, 1):
                code = item["itemCode"]
                name = item.get("itemName", "")

                if code in done and code in known:
                    self.logger.info(f"[{i}/{len(items)}] 跳过 {code}")
                    continue

                try:
                    self.logger.info(f"[{i}/{len(items)}] 抓取 {code} {name}")
                    detail = self.get_detail(code, dep)
                    if not detail:
                        raise RuntimeError("detail empty")

                    obj = self.parse_data(detail, dep)
                    obj["itemCode"] = code
                    if not obj["title"]:
                        obj["title"] = name

                    replaced = False
                    for idx, old in enumerate(records):
                        if str(old.get("itemCode")) == code:
                            records[idx] = obj
                            replaced = True
                            break
                    if not replaced:
                        records.append(obj)
                        known.add(code)

                    done.add(code)
                    self.progress["done_item_codes"] = sorted(done)
                    self._save_json(self.output_file, records)
                    self._save_json(PROGRESS_FILE, self.progress)

                except Exception as e:
                    self.logger.error(f"失败 itemCode={code}: {e}")
                    with open(FAILED_FILE, "a", encoding="utf-8") as f:
                        f.write(json.dumps({"department": dep, "itemCode": code, "reason": str(e)}, ensure_ascii=False) + "\n")

                sleep_random(SLEEP_MIN, SLEEP_MAX)

            self.progress.setdefault("departments_done", {})[dep] = True
            self._save_json(PROGRESS_FILE, self.progress)

        self.logger.info(f"抓取完成，共 {len(records)} 条")
        return records