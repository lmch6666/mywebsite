# -*- coding: utf-8 -*-
"""把 战术分析_汇总.json（最新版，32 条）替换合并进 public/meta.json
- key = NFKC(name) 去空格（与 meta.json 一致）
- 已存在条目：保留原 name 值，仅替换 tags/competitive_evaluation/role/responsibility/archetype/usage_scenario
- 丢弃 inference_chain（meta.json 无此字段）
- 序列化：一行一条 compact、key 按码位升序、{\n...\n}
- 例外：踏冰人偶 按上次决定跳过（保留手写版）
"""
import json, os, sys, unicodedata, shutil

APPDIR = r"D:/Desktop/宝可梦/程序模板/apps/PortfolioWebsite"
META = APPDIR + "/public/meta.json"
SRC  = r"D:/Desktop/宝可梦/小程序/新宝可梦/战术分析_汇总.json"
ORDER = ["name", "tags", "competitive_evaluation", "role", "responsibility", "archetype", "usage_scenario"]
SKIP = {"踏冰人偶"}

def nk(n): return unicodedata.normalize("NFKC", n).replace(" ", "")
def dump(d):
    return "{\n" + ",\n".join('"%s": %s' % (k, json.dumps(d[k], ensure_ascii=False, separators=(",", ":"))) for k in sorted(d)) + "\n}"

meta = json.load(open(META, encoding="utf-8"))
shutil.copyfile(META, APPDIR + "/meta.json.bak")
src = json.load(open(SRC, encoding="utf-8"))
print("备份 -> meta.json.bak ; 原条目 %d ; 源 %d 条" % (len(meta), len(src)))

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
    if key in meta:
        replaced.append(key)
    else:
        added.append(key)
    meta[key] = entry

out = dump(meta)
json.loads(out)
open(META, "w", encoding="utf-8", newline="\n").write(out)
print("替换 %d, 新增 %d, 跳过 %d, 合并后 %d" % (len(replaced), len(added), len(skipped), len(meta)))
print("替换:", "、".join(replaced))
print("新增:", added, "跳过:", skipped)
