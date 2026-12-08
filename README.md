# astrbot_plugin_ccb_super

AstrBot 的群聊插件。玩法是让群友互相「ccb」，插件记下次数、注入量和绝顶数，再出一套排行榜和统计长图。

上游是 [灵煞 / ccb_plus](https://github.com/Koikokokokoro/astrbot_plugin_ccb_plus)。这版把几个坑修了：并发写盘会丢数据、排行榜只显示 QQ 号、报告图片的字体写死在 `/tmp`。另外补了 QQ 官方机器人的适配。

所有内容都是随机文案和概率，不涉及真实行为。装之前先确认群规和平台规则允许这类玩法。

## 安装

```bash
cd /path/to/AstrBot/data/plugins
git clone https://github.com/Bamboorat0908/astrbot_plugin_ccb_super.git
```

在 AstrBot 的插件管理页填仓库地址也行。装完重载插件即可，没有额外 Python 依赖，画图用的是 AstrBot 自带的 Pillow。

## 用法

群里发一句：

```text
ccb @某位群友
```

不 @ 人的话，开了 `self_ccb` 就对自己施放；没开会回一句吐槽。

然后看榜：

```text
ccbtop
ccbvol
ccbinfo @某人
```

## 指令

核心玩法：

| 指令 | 作用 |
| --- | --- |
| `ccb [@某人]` | 发起一次 ccb |
| `qzccb [@某人]` | 强制 ccb，无视绝顶冷却，100% 绝顶，但养胃照样生效 |
| `ccbswitch on/off` | 开关本群玩法，仅管理员。状态会写盘，重启不丢 |

榜单和档案：

| 指令 | 看什么 |
| --- | --- |
| `ccbtop` | 被 ccb 次数 TOP5 |
| `ccbvol` | 被注入总量 TOP5 |
| `ccbclimax` | 绝顶次数 TOP5 |
| `ccbmax` | 单次最大注入 TOP5，附出手者 |
| `ccbinfo [@某人]` | 个人档案：初体验、总次数、总量、绝顶数 |
| `ccbachieve [@某人]` | 成就墙 |
| `xnn` | 小南梁指数 TOP5，被动多主动少的排前面 |

统计：

| 指令 | 产出 |
| --- | --- |
| `ccbreport` | 本群统计长图，总览卡片加 7 个榜单 |
| `ccbglobal` | 跨群汇总长图 |
| `ccbtoday` | 今日文字日报，统计过去 24 小时 |

`ccbtoday` 读的是 `ccb_log.json`，所以要先开 `is_log`。没开只会显示「今日暂无记录」。

## 一次 ccb 发生了什么

```text
群开关 → 养胃检查 → 找目标 → 白名单 → 绝顶冷却
   → 挣脱判定 → 连击计数 → 暴击 → 写入战绩 → 绝顶判定 → 成就检查
```

任何一环都可能改变结果，所以同一条指令不会给出同样的回复。

### 养胃

连着 ccb 会越来越容易炸膛。每成功一次，下一次的炸膛概率按 `min(0.02 × n², 1)` 往上抬，n 是已经连着成功的次数：

| 连续第几次 | 1 | 2 | 3 | 5 | 7 | 8+ |
| --- | --- | --- | --- | --- | --- | --- |
| 炸膛概率 | 0% | 2% | 8% | 32% | 72% | 98% |

炸膛后进入 `yw_ban_duration` 冷却，默认 3600 秒。停手超过 `yw_reset_timeout`（默认 300 秒）计数归零。

### 挣脱

普通群友 5% 的概率跑掉。`special_users` 里的用户第一次 100%，第二次 50%，第三次 30%，第四次起不再挣脱。

跑掉的人会被记仇。下次对同一个人出手时，会先来一句「上次让你逃掉了……」，再正常结算。

### 连击

同一个人对同一个目标在 30 分钟内连续互动，就算连击。连击数不同，绝顶概率也不一样，特殊用户走另一套数值：

| 连击数 | 普通目标 | 特殊用户 |
| --- | --- | --- |
| 1–2 | 20% | 50% |
| 3–4 | 25% | 40% |
| 5–6 | 35% | 55% |
| 7+ | 100% | 100% |

### 绝顶冷却

普通用户 30 分钟，`special_users` 15 分钟。冷却期内被 ccb 会被拒绝，并提示可以用 `qzccb` 强闯。

### 暴击

按 `crit_prob` 判定，默认 0.2。命中后注入量翻倍，文案里会标出来。

### 白名单

`white_list` 里的 id 不能被 ccb，指令直接返回「受保护的用户」。官方机器人要填 openid。

## 成就

| 成就 | 解锁条件 |
| --- | --- |
| 初体验 | 第一次 ccb 成功 |
| 连击大师 | 单次连击到 7 |
| 绝顶高手 | 累计让别人绝顶 20 次 |
| 绝顶杂鱼 | 累计被绝顶 10 次 |
| 征服者 | 累计 ccb 成功 50 次 |
| 永动机 | 连击 ≥3 且完成一次挣脱复仇 |
| 全成就 | 集齐以上 6 个 |

解锁时会在群里 @ 你播报。成就按群统计，换个群要从头刷。

## 平台

| 平台 | 适配器 | 情况 |
| --- | --- | --- |
| OneBot 11 | `aiocqhttp` / NapCat / LLOneBot / Lagrange | 全都能用。能查群名片、显示 QQ 头像、白名单填 QQ 号 |
| QQ 官方机器人 | `qq_official` / `qq_official_webhook` | 能跑，但有降级，见下 |
| 其他 | Telegram / Discord 等 | 没测过。命令逻辑不依赖平台，但 @ 和发图取决于适配器 |

官方机器人有三处绕不过去：

1. 只有 openid，拿不到 QQ 号。白名单、`special_users`、`admin_ids` 都要填 openid，填号码无效。
2. 查不到陌生人资料，昵称靠缓存。没学到之前显示成 `群友XXXX`（openid 后 4 位），多聊几次就补上了。
3. 单条消息的被动回复次数有限。`qzccb` 一次可能发两三条，高频用会触发限流。

## 配置

在 AstrBot 管理面板的插件配置里改，改完重载。

| 配置项 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `yw_ban_duration` | int | `3600` | 炸膛后冷却多久（秒） |
| `yw_reset_timeout` | int | `300` | 多久不 ccb 就重置计数（秒） |
| `white_list` | list | `[]` | 受保护、不能被 ccb 的 id |
| `self_ccb` | bool | `false` | 允许不对人施放（0721） |
| `crit_prob` | float | `0.2` | 暴击概率 |
| `is_log` | bool | `false` | 记逐条明细，`ccbtoday` 要用 |
| `special_users` | list | `["743901524"]` | 特殊用户，专属挣脱和更高绝顶概率 |
| `admin_ids` | list | `[]` | 额外允许执行 `ccbswitch` 的用户 id |

`is_log` 建议只在需要日报时开。一直开着 `ccb_log.json` 会一直涨。

## 数据

都在 AstrBot 的插件数据目录，按群分开存。卸载重装不会丢，除非把目录删了。

```text
data/plugin_data/astrbot_plugin_ccb_super/
├── ccb.json          # 次数、注入量、max、绝顶、成就、群开关
├── ccb_log.json      # 逐条明细，is_log 开启时写入
└── nick_cache.json   # id 到昵称的缓存
```

写入用临时文件加 `os.replace` 替换，中途断电不太容易把 json 写坏。升级前还是建议备份一次。

从旧版升级会自动把 `data/ccb.json` 迁移过来。

## 附带脚本

`scripts/ccb_daily_report.py` 可以挂定时任务，把日报写成文本再推出去：

```bash
python3 scripts/ccb_daily_report.py --group 123456789 --hours 24 --out /tmp/ccb_daily.txt
```

参数有 `--log`、`--nick-cache`、`--group`、`--hours`、`--out`，不给路径就默认读插件数据目录。

## 常见问题

**排行榜怎么全是 QQ 号？**

旧版用的是 `get_stranger_info`，对非好友经常失败。现在优先 `get_group_member_info`，群名片优先，昵称其次，查到的落盘缓存。如果还是号码，先看协议端有没有群成员信息权限，或者让本人发一句指令把昵称学进来。

**官方机器人为什么没头像？**

官方 API 不提供按 openid 查头像。插件只对发送者本人用消息自带的 `avatar`，其他人直接省略图片，不会报错。

**报告图片中文变方块？**

插件按这个顺序找字体：插件目录下的 `res/wqy-microhei.ttc` 或 `res/font.ttf`（仓库里没带，自己放一个进去最省事）→ 系统常见路径 → fontconfig 探测 → Pillow 默认字体。全都没找到时中文会变成方块。系统装一个也行：

```bash
sudo apt install fonts-wqy-microhei
```

**会不会把群刷爆？**

不会主动发消息，只回应指令，还有养胃限流兜着。

## 没做和已知问题

- Windows 上没测过，字体探测那条路只在 Linux 验证过。
- 官方机器人拿不到群成员列表，所以昵称只能靠聊出来，这是平台限制，改不了。
- 没有迁移工具处理跨大版本的字段变化，只做了路径迁移。
- 内存里的连击、冷却、养胃状态不落盘，重载插件会清空。次数和战绩不受影响。

## 许可

[AGPL-3.0](./LICENSE)，跟上游一致。

上游：[灵煞 / ccb_plus](https://github.com/Koikokokokoro/astrbot_plugin_ccb_plus)
维护：[Bamboorat0908](https://github.com/Bamboorat0908)

跑出问题带日志和插件版本提 issue。
