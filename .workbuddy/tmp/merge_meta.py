# -*- coding: utf-8 -*-
"""把 新宝可梦/战术分析/*_analysis.json 合并进 PortfolioWebsite/public/meta.json
格式完全对齐 meta.json：key=name(NFKC去空格)，字段序 name/tags/competitive_evaluation/role/responsibility/archetype/usage_scenario
丢弃 inference_chain（meta.json 无此字段）。已存在的 key 跳过。
"""
import json, glob, os, sys, unicodedata, shutil

META = r"D:/Desktop/宝可梦/程序模板/apps/PortfolioWebsite/public/meta.json"
SRC  = r"D:/Desktop/宝可梦/小程序/新宝可梦/战术分析"
ORDER = ["name", "tags", "competitive_evaluation", "role", "responsibility", "archetype", "usage_scenario"]

def norm_key(name):
    return unicodedata.normalize("NFKC", name).replace(" ", "")

def load_meta():
    raw = open(META, encoding="utf-8").read()
    return raw, json.loads(raw)

def dump_meta(d):
    parts = []
    for k in sorted(d.keys()):
        parts.append('"%s": %s' % (k, json.dumps(d[k], ensure_ascii=False, separators=(",", ":"))))
    return "{\n" + ",\n".join(parts) + "\n}"

raw, meta = load_meta()
shutil.copyfile(META, META.replace("public/meta.json", "meta.json.bak"))
print("backup -> meta.json.bak ; 原条目数 =", len(meta))

added, skipped = [], []
for f in sorted(glob.glob(os.path.join(SRC, "*_analysis.json"))):
    a = json.load(open(f, encoding="utf-8"))
    key = norm_key(a["pokemon"])
    if key in meta:
        skipped.append((os.path.basename(f), key))
        continue
    entry = {}
    for fld in ORDER:
        if fld == "name":
            entry["name"] = a["pokemon"]
        elif fld not in a:
            print("!! 缺字段", fld, os.path.basename(f)); sys.exit(1)
        else:
            entry[fld] = a[fld]
    missing = [k for k in a if k not in ("pokemon", "inference_chain") and k not in entry]
    if missing:
        print("!! 未映射字段", missing, os.path.basename(f)); sys.exit(1)
    meta[key] = entry
    added.append((os.path.basename(f), key))

out = dump_meta(meta)
json.loads(out)  # 自检
open(META, "w", encoding="utf-8", newline="\n").write(out)
print("新增 %d 条, 跳过 %d 条, 合并后 = %d" % (len(added), len(skipped), len(meta)))
for x in added: print("  +", x[1], "  <-", x[0])
for x in skipped: print("  = skip", x[1], "  <-", x[0])
