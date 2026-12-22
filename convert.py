#!/usr/bin/env python3
"""把上游 classical .list 规则转换为 Loon 格式。

上游只收还在持续更新的仓库（见 sources.yaml）。
转换做的事：
- 只保留 Loon 支持的规则类型，其余（PROCESS-NAME、AND/OR/NOT 逻辑规则等）丢弃并计数
- 去掉行尾策略（如果有），Loon 规则集不带策略，策略在引用处指定
- 去重、排序，生成带文件头的 rule/Loon/<Name>/<Name>.list
"""
import datetime
import pathlib
import sys
import urllib.request

try:
    import yaml
except ImportError:
    sys.exit("需要 PyYAML: pip install pyyaml")

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "rule" / "Loon"

# Loon 支持的规则类型
LOON_TYPES = {
    "DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD",
    "IP-CIDR", "IP-CIDR6", "GEOIP", "USER-AGENT", "URL-REGEX",
}
# 行尾可能出现的策略名，转换时去掉
POLICIES = {"PROXY", "DIRECT", "REJECT", "REJECT-DICT", "REJECT-ARRAY",
            "REJECT-200", "REJECT-IMG", "REJECT-TINYGIF", "REJECT-VIDEO",
            "REJECT-DROP", "REJECT-NO-DROP"}


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "loon-rules-converter"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def convert(text: str):
    rules, dropped = [], {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("//"):
            continue
        parts = [p.strip() for p in line.split(",")]
        rtype = parts[0].upper()
        if rtype not in LOON_TYPES:
            dropped[rtype] = dropped.get(rtype, 0) + 1
            continue
        # 去掉行尾策略（no-resolve 等参数保留）
        if len(parts) > 2 and parts[-1].upper() in POLICIES:
            parts = parts[:-1]
        if len(parts) < 2 or not parts[1]:
            continue
        rules.append(",".join([rtype] + parts[1:]))
    # 去重保序后排序，方便 diff
    rules = sorted(set(rules))
    return rules, dropped


def write_list(name: str, rules, source_url: str):
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8)))
    header = [
        f"# NAME: {name}",
        "# FORMAT: Loon",
        f"# SOURCE: {source_url}",
        f"# UPDATED: {now:%Y-%m-%d %H:%M:%S} (UTC+8)",
        f"# TOTAL: {len(rules)}",
        "",
    ]
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{name}.list").write_text("\n".join(header + rules) + "\n", encoding="utf-8")


def main():
    cfg = yaml.safe_load((ROOT / "sources.yaml").read_text(encoding="utf-8"))
    sources = cfg.get("sources") or {}
    extra = cfg.get("extra") or {}
    failed = []
    for name, url in sources.items():
        try:
            rules, dropped = convert(fetch(url))
        except Exception as e:
            print(f"[FAIL] {name}: {e}")
            failed.append(name)
            continue
        for line in extra.get(name, []):
            if line not in rules:
                rules.append(line)
        rules = sorted(set(rules))
        write_list(name, rules, url)
        note = f" (丢弃不支持类型: {dropped})" if dropped else ""
        print(f"[OK] {name}: {len(rules)} 条{note}")
    # 只有本地补充、没有上游的服务
    for name, lines in extra.items():
        if name not in sources:
            rules, _ = convert("\n".join(lines))
            write_list(name, rules, "local extra rules")
            print(f"[OK] {name}: {len(rules)} 条 (本地补充)")
    if failed:
        print(f"失败: {failed}（保留旧文件不覆盖）")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
