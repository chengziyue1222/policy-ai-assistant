code = """

# ============ Source 2: zwfw.hubei.gov.cn ============

ZWFW_ITEMS = [
    {"id":"B0501",        "title":"\u5efa\u8bbe\u9879\u76ee\u73af\u5883\u5f71\u54cd\u8bc4\u4ef7\u5ba1\u6279",      "cat":"\u73af\u8bc4\u5ba1\u6279"},
    {"id":"B040102",      "title":"\u6392\u6c61\u8bb8\u53ef\u8bc1\u529e\u7406",                                    "cat":"\u6392\u6c61\u8bb8\u53ef"},
    {"id":"107010",       "title":"\u5efa\u8bbe\u9879\u76ee\u914d\u5957\u73af\u4fdd\u8bbe\u65bd\u9a8c\u6536",      "cat":"\u73af\u8bc4\u5ba1\u6279"},
    {"id":"202107280013", "title":"\u6c61\u67d3\u6392\u653e\u8bb8\u53ef\u8bc1\u5185\u5bb9\u53d8\u66f4",            "cat":"\u6392\u6c61\u8bb8\u53ef"},
    {"id":"202107280014", "title":"\u6c61\u67d3\u6392\u653e\u8bb8\u53ef\u8bc1\u5ef6\u7eed",                        "cat":"\u6392\u6c61\u8bb8\u53ef"},
    {"id":"B010201",      "title":"\u5efa\u8bbe\u9879\u76ee\u73af\u4fdd\u8bbe\u65bd\u9a8c\u6536\u548c\u5907\u6848", "cat":"\u73af\u8bc4\u5ba1\u6279"},
    {"id":"20201094",     "title":"\u5efa\u8bbe\u9879\u76ee\u73af\u8bc4\u6587\u4ef6\u5907\u6848",                  "cat":"\u73af\u8bc4\u5ba1\u6279"},
    {"id":"202105120001", "title":"\u73af\u5883\u5f71\u54cd\u767b\u8bb0\u529e\u7406",                              "cat":"\u73af\u8bc4\u5ba1\u6279"},
]

def crawl_zwfw(sess, seen):
    results = []
    base = "http://zwfw.hubei.gov.cn"
    for item in ZWFW_ITEMS:
        url = base + "/webview/bmfw/bmfw_check.html?bmfwId=" + item["id"]
        if url in seen: continue
        seen.add(url)
        print("  [zwfw] " + item["title"])
        _, soup = fetch(sess, url, "utf-8")
        if not soup:
            content = item["title"] + "\u662f\u6e56\u5317\u7701\u653f\u52a1\u670d\u52a1\u7f51\u529e\u4e8b\u6307\u5357\u9879\u76ee\uff0c\u5c5e\u4e8e" + item["cat"] + "\u7c7b\u653f\u7b56\u3002"
            results.append({"title":item["title"],"date":"","content":content,"category":item["cat"],"source":"\u6e56\u5317\u7701\u653f\u52a1\u670d\u52a1\u7f51","url":url})
        else:
            try:
                title = item["title"]
                nd = soup.select_one("h1,.item-title,.title")
                if nd and nd.get_text(strip=True): title = nd.get_text(" ",strip=True)
                content = ""
                for sel in [".bmfw-content",".item-content",".content",".main","article"]:
                    nd2 = soup.select_one(sel)
                    if nd2:
                        for rm in nd2.select("script,style"): rm.decompose()
                        content = clean(nd2.get_text("\n",strip=True))
                        if len(content) > MIN_CONTENT: break
                if len(content) < MIN_CONTENT:
                    content = item["title"] + "\u662f\u6e56\u5317\u7701\u653f\u52a1\u670d\u52a1\u7f51\u529e\u4e8b\u6307\u5357\u9879\u76ee\u3002"
                results.append({"title":title,"date":"","content":content[:2000],"category":item["cat"],"source":"\u6e56\u5317\u7701\u653f\u52a1\u670d\u52a1\u7f51","url":url})
            except Exception as e:
                print("  [WARN] zwfw " + str(e))
        time.sleep(SLEEP_S)
    return results


# ============ Source 3: mee.gov.cn ============

MEE_LISTS = [
    {"url":"https://www.mee.gov.cn/ywgz/fgbz/xywj/","name":"\u751f\u6001\u73af\u5883\u90e8-\u884c\u4e1a\u6587\u4ef6"},
    {"url":"https://www.mee.gov.cn/ywgz/fgbz/bz/",  "name":"\u751f\u6001\u73af\u5883\u90e8-\u73af\u4fdd\u6807\u51c6"},
]

def parse_mee_list(sess, list_url, src_name):
    print("  [LIST] " + list_url)
    _, soup = fetch(sess, list_url, "utf-8")
    if not soup: return []
    links = []
    seen_u = set()
    for a in soup.find_all("a", href=True):
        href = a.get("href","")
        txt = a.get_text(strip=True)
        if len(txt) < 6: continue
        if href.startswith("/") and ("/201" in href or "/202" in href):
            u = "https://www.mee.gov.cn" + href
            if u not in seen_u:
                seen_u.add(u)
                links.append((u, txt))
    print("  [LIST] links=" + str(len(links)))
    return links[:15]

def parse_mee_detail(sess, url, src_name):
    _, soup = fetch(sess, url, "utf-8")
    if not soup: return None
    try:
        title = ""
        nd = soup.select_one("h1,.article-title,.title")
        if nd: title = nd.get_text(" ",strip=True)
        if not title and soup.title:
            title = soup.title.get_text(" ",strip=True).split("-")[0].strip()
        if not title or len(title) < 4: return None
        date = ""
        nd = soup.select_one(".info,.date,.time,.pub-date")
        if nd: date = get_date(nd.get_text(" ",strip=True))
        if not date: date = get_date(soup.get_text(" ")[:500])
        content = ""
        for sel in [".TRS_Editor",".article-content","#zoom",".content",".con"]:
            nd2 = soup.select_one(sel)
            if nd2:
                for rm in nd2.select("script,style"): rm.decompose()
                content = clean(nd2.get_text("\n",strip=True))
                if len(content) > MIN_CONTENT: break
        if len(content) < MIN_CONTENT: return None
        return {"title":title,"date":date,"content":content[:2000],"category":classify(title,content),"source":src_name,"url":url}
    except Exception as e:
        print("  [WARN] mee " + str(e))
        return None

def crawl_mee(sess, seen):
    results = []
    for src in MEE_LISTS:
        print("\n[SRC] " + src["name"])
        items = parse_mee_list(sess, src["url"], src["name"])
        for u, txt in items:
            if u in seen: continue
            seen.add(u)
            print("  [\u6293\u53d6] " + u)
            item = parse_mee_detail(sess, u, src["name"])
            time.sleep(SLEEP_S)
            if not item: continue
            results.append(item)
            print("  [OK] [" + item["category"] + "] " + item["title"][:45])
    return results


# ============ \u4fdd\u5b58 & \u4e3b\u7a0b\u5e8f ============

def save(items):
    import os
    os.makedirs("data", exist_ok=True)
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)
    print("[SAVE] " + str(len(items)) + " \u6761 -> " + OUTPUT_JSON)
    try:
        import pandas as pd
        pd.DataFrame(items).to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")
        print("[SAVE] " + str(len(items)) + " \u6761 -> " + OUTPUT_CSV)
    except Exception as e:
        print("[WARN] CSV: " + str(e))

def main():
    print("\u5f00\u59cb\u6293\u53d6\u6e56\u5317\u7701\u751f\u6001\u73af\u5883\u653f\u7b56\u6570\u636e...")
    sess = requests.Session()
    sess.headers.update(HEADERS)
    try: sess.get("http://zwfw.hubei.gov.cn/", timeout=15)
    except: pass
    seen, all_items = set(), []
    print("\n" + "="*50 + "\nhberec.com")
    all_items.extend(crawl_hberec(sess, seen))
    print("\n" + "="*50 + "\n\u6e56\u5317\u653f\u52a1\u670d\u52a1\u7f51")
    all_items.extend(crawl_zwfw(sess, seen))
    print("\n" + "="*50 + "\n\u751f\u6001\u73af\u5883\u90e8")
    all_items.extend(crawl_mee(sess, seen))
    print("\n\u5171: " + str(len(all_items)) + " \u6761")
    if not all_items:
        print("[ERROR] \u672a\u6293\u5230\u6570\u636e")
        return
    save(all_items)
    from collections import Counter
    for cat, cnt in Counter(x["category"] for x in all_items).most_common():
        print("  " + cat + ": " + str(cnt))
    for x in all_items[:3]:
        print("  - " + x["title"][:50] + " | " + x["source"])

if __name__ == "__main__":
    main()
"""

with open(r'C:\\Users\\Blake\\Desktop\\policy-ai\\spider.py', 'a', encoding='utf-8') as f:
    f.write(code)
print('part2 done')
