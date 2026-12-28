# -*- coding: utf-8 -*-
"""用更新后的 战术分析_汇总.json 全量替换 public/meta.json 中对应条目（32 条，含踏冰人偶）
- key = NFKC(name) 去空格；已存在则保留档内原 name 值
- 只落 6 个业务字段，丢弃 inference_chain
- 格式严格沿用档内现状：json.dumps(indent=2, ensure_ascii=False)、无尾换行
"""
import json, sys, unicodedata, shutil

APPDIR = r"D:/Desktop/宝可梦/程序模板/apps/PortfolioWebsite"
META = APPDIR + "/public/meta.json"
SRC  = r"D:/Desktop/宝可梦/小程序/新宝可梦/战术分析_汇总.json"
ORDER = ["name", "tags", "competitive_evaluation", "role", "responsibility", "archetype", "usage_scenario"]
SKIP = set()  # 本次全量替换（含踏冰人偶）

nk = lambda n: unicodedata.normalize("NFKC", n).replace(" ", "")

meta = json.load(open(META, encoding="utf-8"))
shutil.copyfile(META, APPDIR + "/meta.json.bak")
src = json.load(open(SRC, encoding="utf-8"))
print("备份 meta.json.bak；档内 %d 条，源 %d 条" % (len(meta), len(src)))

replaced, added, skipped = [], [], []
for item in src:
    key = nk(item["pokemon"])
    if key in SKIP:
        skipped.append(key); continue
    entry = {}
    for f in ORDER:
        if f == "name":
            entry["name"] = meta[key]["name"] if key in meta else item["pokemon"]
        elif f not in item:
            print("!! 缺字段", f, key); sys.exit(1)
        else:
            entry[f] = item[f]
    unmapped = [k for k in item if k not in ("pokemon", "inference_chain") and k not in entry]
    if unmapped:
        print("!! 未映射字段", unmapped, key); sys.exit(1)
    (replaced if key in meta else added).append(key)
    meta[key] = entry

out = json.dumps(meta, ensure_ascii=False, indent=2)
json.loads(out)
open(META, "w", encoding="utf-8", newline="\n").write(out)
print("替换 %d / 新增 %d / 跳过 %d / 合并后 %d" % (len(replaced), len(added), len(skipped), len(meta)))
print("新增:", added, "跳过:", skipped)
