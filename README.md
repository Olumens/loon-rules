# loon-rules

把还在持续更新的上游规则仓库，自动转换为 Loon 格式的规则集。
每天北京时间 08:30 由 GitHub Actions 自动拉取、转换、提交。

## 上游来源（只收持续更新的仓库）

- [v2fly/domain-list-community](https://github.com/v2fly/domain-list-community)：geosite 全量域名（Telegram、Twitter、YouTube、Google、Apple、TikTok、GitHub、Gemini、OpenAI、Muse）
- [ACL4SSR/ACL4SSR](https://github.com/ACL4SSR/ACL4SSR)、[QuixoticHeart/rule-set](https://github.com/QuixoticHeart/rule-set)、[VPSDance/ai-proxy-rules](https://github.com/VPSDance/ai-proxy-rules)：同名规则集合并去重，补 IP 段和边缘域名；Antigravity 来自 VPSDance
- GoogleVoice：本地补充（上游专用规则不全）

## 使用

在 Loon 配置的 `[Rule]` 段引用，策略换成你自己的策略组：

```
RULE-SET,https://raw.githubusercontent.com/Olumens/loon-rules/main/rule/Loon/Telegram/Telegram.list,PROXY
```

可用规则集：Telegram、Twitter、YouTube、Google、Apple、TikTok、GitHub、Gemini、OpenAI、Muse、Antigravity、GoogleVoice

## 自己加规则

编辑 `sources.yaml`：

- `sources`：加一行 `名称: 上游.list地址`，下次转换自动生成 `rule/Loon/名称/名称.list`
- `extra`：给某个服务补本地规则，或新建只有本地规则的服务

## 本地运行

```bash
pip install pyyaml
python convert.py
```
