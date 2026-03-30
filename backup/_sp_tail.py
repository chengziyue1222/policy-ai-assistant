import os

tail = '''
                nd2.select("script,style"):
                        rm.decompose()
                    content = clean(nd2.get_text("\\n", strip=True))
                    if len(content) > MIN_CONTENT:
                        break
        if len(content) < MIN_CONTENT:
            return None
        return {
            "title": title,
            "date": date,
            "content": content[:2000],
            "category": classify(title, content),
            "source": src_name,
            "url": url,
        }
    except Exception as e:
        print("  [WARN] mee " + str(e))
        return None


def crawl_mee(sess, seen):
    results = []
    for src in MEE_LISTS:
        print("\n[SRC] " + src["name"])
        items = parse_mee_list(sess, src["url"], src["name"])
        for u, txt in items:
            if u in seen:
                continue
            seen.add(u)
            print("  [\u6293\u53d6] " + u)
            item = parse_mee_detail(sess, u, src["name"])
            time.sleep(SLEEP_S)
            if not item:
                continue
            results.append(item)
            print("  [OK] [" + item["category"] + "] " + item["title"][:45])
    return results


# ===== \u4fdd\u5b58 =====

def save(items):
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


# ===== \u4e3b\u7a0b\u5e8f =====

def main():
    print("\u5f00\u59cb\u6293\u53d6\u6e56\u5317\u7701\u751f\u6001\u73af\u5883\u653f\u7b56\u6570\u636e...")
    sess = requests.Session()
    sess.headers.update(HEADERS)
    try:
        sess.get("http://zwfw.hubei.gov.cn/", timeout=15)
    except Exception:
        pass
    seen = set()
    all_items = []

    print("\n" + "=" * 50 + "\nhberec.com \u6765\u6e90")
    all_items.extend(crawl_hberec(sess, seen))

    print("\n" + "=" * 50 + "\n\u6e56\u5317\u653f\u52a1\u670d\u52a1\u7f51")
    all_items.extend(crawl_zwfw(sess, seen))

    print("\n" + "=" * 50 + "\n\u751f\u6001\u73af\u5883\u90e8")
    all_items.extend(crawl_mee(sess, seen))

    print("\n\u5171: " + str(len(all_items)) + " \u6761")
    if not all_items:
        print("[ERROR] \u672a\u6293\u5230\u6570\u636e")
        return
    save(all_items)
    from collections import Counter
    print("\n\u5206\u7c7b\u7edf\u8ba1:")
    for cat, cnt in Counter(x["category"] for x in all_items).most_common():
        print("  " + cat + ": " + str(cnt))
    print("\n\u793a\u4f8b:")
    for x in all_items[:3]:
        print("  - " + x["title"][:50] + " | " + x["source"])


if __name__ == "__main__":
    main()
'''

with open(r\'C:\\Users\\Blake\\Desktop\\policy-ai\\spider.py\', \'a\', encoding=\'utf-8\') as f:
    f.write(tail)
print(\'tail appended\')
'''
