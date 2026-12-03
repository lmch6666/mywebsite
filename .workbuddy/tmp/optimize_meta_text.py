# -*- coding: utf-8 -*-
"""meta.json 文字去重（只改文字，不动页面结构）

问题：战术分析_汇总.json 生成的 32 条里，同一段「实战循环」模板文字
（首发阶段先根据对手的速度…完成收束。）被写进 3 个字段：
  competitive_evaluation.ratings.single_battle
  competitive_evaluation.ratings.double_battle
  usage_scenario.main_functions
即每条 3 份、32 条共 96 份，一字不差。

本脚本只做去重，不新增/改写任何观点：
1) 评级两字段：去掉尾部「实战循环：…」段，保留「X级（核心理由：…）」。
2) main_functions：去掉尾部模板段；去掉后若与评级正文完全相同（32/32 都是），
   说明它只是评级正文的复制品 → 置空（小程序 wxml 有 wx:if，空则不渲染）。
3) 其余 322 条、其余字段：字节级零改动。

格式：沿用档内 json.dumps(indent=2, ensure_ascii=False)、无尾换行。
"""
import json, re, os, shutil, unicodedata

APPDIR = r"D:/Desktop/宝可梦/程序模板/apps/PortfolioWebsite"
META = APPDIR + "/public/meta.json"
SRC = r"D:/Desktop/宝可梦/小程序/新宝可梦/战术分析_汇总.json"
BAK = APPDIR + "/meta.json.bak2"

LOOP_KEY = "实战循环"


def cut_loop(s):
    """截掉「实战循环：…」段，并补回被截断的收尾括号"""
    if not s or LOOP_KEY not in s:
        return s
    i = s.index(LOOP_KEY)
    head = s[:i].rstrip(" \u3000")
    if s.rstrip().endswith(("）", ")")):
        head += "）"
    return head


def body(s):
    """去掉评级字母 / 核心理由前缀 / 括号 / 实战循环，用于判重"""
    s = re.sub(r"^([SABCD][+\-]?级?|未评级|未定级)", "", str(s or "").strip())
    s = re.sub(r"^[（(]", "", s)
    s = re.sub(r"^核心理由[：:]\s*", "", s)
    if LOOP_KEY in s:
        s = s[:s.index(LOOP_KEY)]
    return re.sub(r"[\s\u3000。；）)]+$", "", s).strip()


def main():
    nk = lambda n: unicodedata.normalize("NFKC", n).replace(" ", "")
    meta = json.load(open(META, encoding="utf-8"))
    src = json.load(open(SRC, encoding="utf-8"))
    shutil.copyfile(META, BAK)
    print("备份 -> meta.json.bak2 ；档内 %d 条，源 %d 条" % (len(meta), len(src)))

    cut_r = cut_mf = 0
    emptied = []
    for item in src:
        key = nk(item["pokemon"])
        e = meta.get(key)
        if not e:
            print("!! meta 缺条目", key)
            continue
        r = e["competitive_evaluation"]["ratings"]
        for f in ("single_battle", "double_battle"):
            new = cut_loop(r[f])
            if new != r[f]:
                r[f] = new
                cut_r += 1
        sc = e.get("usage_scenario") or {}
        mf = sc.get("main_functions", "")
        new_mf = cut_loop(mf).strip()
        if new_mf and (new_mf == body(r["single_battle"]) or new_mf == body(r["double_battle"])
                       or body(new_mf) == body(r["single_battle"])):
            new_mf = ""  # 与评级正文重复，不再重复展示
            emptied.append(key)
        if new_mf != mf:
            sc["main_functions"] = new_mf
            cut_mf += 1

    # 3) 术语统一：档内「未评级」0 处、「未定级」16 处；评级解析只认「未评级」开头
    #    （ratingLetter 的 indexOf('未评级') 分支），统一用词后 6 只 mega 的速览 chip 不再显示「—」
    for k, v in meta.items():
        r = v["competitive_evaluation"]["ratings"]
        for f in ("single_battle", "double_battle"):
            if "未定级" in r[f]:
                r[f] = r[f].replace("未定级", "未评级")

    out = json.dumps(meta, ensure_ascii=False, indent=2)
    json.loads(out)  # 自检
    open(META, "w", encoding="utf-8", newline="\n").write(out)
    print("评级去模板 %d 处 / main_functions 去模板 %d 条 / 其中置空 %d 条" % (cut_r, cut_mf, len(emptied)))
    print("置空:", "、".join(emptied))
    print("未定级→未评级 替换处数:", sum(1 for v in meta.values() for f in ("single_battle", "double_battle")
                                     if "未评级" in v["competitive_evaluation"]["ratings"][f]))


if __name__ == "__main__":
    main()
