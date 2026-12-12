# resolver

## 使用方法

### 环境要求

- Resolver：Java 17 或更高版本
- `fix_resolver_2026.py`：Python 3
- 以下命令均在 `resolver` 目录下执行

### 完整流程示例：使用 test_2026 数据

`test_2026/` 是仓库中自带的测试样例，使用去年导出的真实比赛数据，适合先跑通整个流程，再替换为正式比赛数据。

#### 1. 确认目录和原始数据

测试数据目录结构如下：

```text
test_2026/
├── raw/
│   └── event-feed.ndjson    # 去年导出的原始事件流
├── event-feed.ndjson        # 脚本生成、可供 Resolver 使用的事件流
└── awards.txt               # 冠亚季军、金银铜选手姓名
```

其中 `test_2026/raw/event-feed.ndjson` 是输入文件，`test_2026/event-feed.ndjson` 和 `test_2026/awards.txt` 是输出文件。重新运行生成命令会覆盖输出文件。

#### 2. 生成 test_2026 事件流

macOS / Linux：

```bash
python3 fix_resolver_2026.py \
  --input test_2026/raw/event-feed.ndjson \
  --output test_2026/event-feed.ndjson
```

Windows CMD：

```bat
python fix_resolver_2026.py --input test_2026\raw\event-feed.ndjson --output test_2026\event-feed.ndjson
```

Windows PowerShell：

```powershell
python .\fix_resolver_2026.py --input .\test_2026\raw\event-feed.ndjson --output .\test_2026\event-feed.ndjson
```

当前测试数据运行成功后会输出类似信息：

```text
已生成：.../test_2026/event-feed.ndjson
奖项名单：.../test_2026/awards.txt
正式队伍：73，打星队伍：11
正式通过人数：65
冠军：1，亚军：1，季军：1
金牌：4，银牌：14，铜牌：21
组织：7
```

> 上面的命令将测试结果单独输出到 `test_2026/event-feed.ndjson`；正式使用时将 `--output` 改为实际输出路径即可。

##### `awards.txt` 内容说明

脚本会在 `--output` 指定的 NDJSON 文件所在目录生成 `awards.txt`，例如输出为 `test_2026/event-feed.ndjson` 时，奖项名单为 `test_2026/awards.txt`。文件使用带 BOM 的 UTF-8 编码，避免 Windows 打开时中文乱码。

文件内容依次包括：

- 标题和分隔线
- 正式队伍、打星队伍数量
- 冠军、亚军、季军、金牌、银牌、铜牌分组
- 每个奖项的人数和编号姓名列表
- 冠亚季军与原金奖关系的说明

单个奖项的格式示例：

```text
【冠军】（1 人）
----------------------------------------
 1. 周鹏
```

> 冠亚季军取原金奖前三名，金牌名单为剩余金奖选手；重新运行脚本会覆盖同名 `awards.txt`。

#### 3. 启动 Resolver

> 三个启动脚本默认使用 `--speed 1.3 --singleStep`，通常只需传入数据文件；显式传入同名参数时以命令行为准。

macOS：

```bash
./resolver_macos.sh test_2026/event-feed.ndjson
```

Windows CMD：

```bat
resolver.bat test_2026\event-feed.ndjson
```

Windows PowerShell：

```powershell
.\resolver.bat .\test_2026\event-feed.ndjson
```

Linux：

```bash
./resolver.sh test_2026/event-feed.ndjson
```

可选参数示例：

```bash
./resolver_macos.sh test_2026/event-feed.ndjson --speed 1.3 --info
```

#### 4. 检查运行结果

Resolver 启动后，日志中应能看到类似输出：

```text
5 awards assigned
Resolving 275 pending submissions out of the 1354 total submissions in the contest...
Done resolving
```

如果没有报错，说明 `test_2026/raw/event-feed.ndjson` 已经成功转换为 Resolver 可用的数据。正式使用时，将 `--input` 和启动参数中的文件路径替换为实际比赛数据即可。

### 1. 生成 2026 比赛数据

原始事件流默认放在：

```text
test_2026/raw/event-feed.ndjson
```

`test_2026/raw/` 中保存的是去年下载的原始 event feed，方便对照查看。脚本需要显式指定输入和输出路径：

- `--input`：原始事件流路径，必填
- `--output`：输出事件流路径，必填
- `--skip`：需要排除的选手显示名，可选，可重复指定

脚本会保留原始 event feed 中的 `organizations` 和每个队伍的 `organization_id`，直接显示原始组织名称（班级或专业），不再单独维护专业映射。所有打星队伍会自动统一加上 `⭐` 前缀，并归入 `observers` 组。

生成处理后的 Resolver 数据：

```bash
python3 fix_resolver_2026.py --input test_2026/raw/event-feed.ndjson --output cdp_2026/event-feed.ndjson
```

Windows 使用：

```bat
python fix_resolver_2026.py --input test_2026\raw\event-feed.ndjson --output cdp_2026\event-feed.ndjson
```

如需排除选手，可以重复传入 `--skip`：

```bash
python3 fix_resolver_2026.py \
  --input test_2026/raw/event-feed.ndjson \
  --output cdp_2026/event-feed.ndjson \
  --skip "选手A" \
  --skip "选手B"
```

命令行中的相对路径基于当前工作目录。

### 2. 使用生成的数据

生成后的 `cdp_2026/event-feed.ndjson` 可以直接作为 Resolver 的启动参数。

macOS：

```bash
./resolver_macos.sh cdp_2026/event-feed.ndjson
```

Windows CMD：

```bat
resolver.bat cdp_2026\event-feed.ndjson
```

Windows PowerShell：

```powershell
.\resolver.bat .\cdp_2026\event-feed.ndjson
```

Linux：

```bash
./resolver.sh cdp_2026/event-feed.ndjson
```

可选参数示例：

```bash
./resolver_macos.sh cdp_2026/event-feed.ndjson --speed 1.3 --info
```

### 3. 使用 CDP 捆绑包

Resolver 可以直接读取 CDP 数据目录，但不能直接把 `cdp.zip` 当作事件流文件启动。使用前需要先解压，再传入解压后的目录。

macOS / Linux：

```bash
unzip cdp.zip
./resolver_macos.sh cdp
```

Linux 使用自己的启动脚本：

```bash
./resolver.sh cdp
```

Windows PowerShell：

```powershell
Expand-Archive .\cdp.zip -DestinationPath .
.\resolver.bat .\cdp
```

### 4. 参数速查表

#### `fix_resolver_2026.py`

| 参数 | 说明 | 示例 |
|---|---|---|
| `--input` | 原始 event feed 路径，必填 | `--input test_2026/raw/event-feed.ndjson` |
| `--output` | 输出 event feed 路径，必填 | `--output test_2026/event-feed.ndjson` |
| `--skip` | 排除指定显示名的选手，可重复指定 | `--skip "选手A" --skip "选手B"` |

#### Resolver 启动脚本

| 参数 | 说明 | 示例 |
|---|---|---|
| 数据源（位置参数） | event feed 文件、CDP 目录或 Contest API 地址 | `.\resolver.bat .\test_2026\event-feed.ndjson` |
| `--speed <factor>` | 滚榜速度倍率；`<1` 减速，`>1` 加速 | `--speed 1.3` |
| `--info` | 显示每个待处理提交的附加信息 | `--info` |
| `--singleStep [startRow]` | 单步模式；可指定从某一行开始 | `--singleStep` |
| `--rowDisplayOffset <num>` | 将奖牌获得者显示区域上移若干行 | `--rowDisplayOffset 4` |
| `--display <num>` | 指定全屏显示器编号 | `--display 2` |
| `--display_name <template>` | 自定义队伍名称显示格式 | `--display_name "{team.name} ({org.name})"` |
| `--test` | 允许对未完成的比赛运行 Resolver | `--test` |
| `--pause <num>` | 从指定暂停点启动，便于测试 | `--pause 3` |
| `--light` | 启用浅色模式 | `--light` |
| `--file <file>` | 从文件加载命令行选项 | `--file options.txt` |
| `--help` | 显示 Resolver 帮助信息 | `--help` |

> 运行时也可以按 `+` / `-` 临时加速或减速，按 `i` 切换附加信息。

#### 常用滚榜控制示例

**自动滚榜，1.3 倍速**

`--speed 1.3` 表示以 1.3 倍速自动解析；`0.5` 为半速，`2` 为两倍速。

macOS：

```bash
./resolver_macos.sh test_2026/event-feed.ndjson --speed 1.3
```

Windows PowerShell：

```powershell
.\resolver.bat .\test_2026\event-feed.ndjson --speed 1.3
```

**单步模式**

添加 `--singleStep` 后，Resolver 不会自动连续解析全部提交，而是每按一次空格或 `f` 推进一步；按 `r` 或 `b` 后退一步。

macOS：

```bash
./resolver_macos.sh test_2026/event-feed.ndjson --singleStep
```

Windows PowerShell：

```powershell
.\resolver.bat .\test_2026\event-feed.ndjson --singleStep
```

如需从第 10 行开始单步：

```powershell
.\resolver.bat .\test_2026\event-feed.ndjson --singleStep 10
```

## event-feed 分析

event-feed 有以下类型

```
{'judgement-types', 'state', 'teams', 'judgements', 'groups', 'submissions', 'languages', 'organizations', 'contest', 'problems'}
```

### judgement-types

定义评测的结果，不要修改

### state

比赛开始结束时间，不要修改

## teams

选手信息，

## judgements

详细的测评记录，不要修改

## groups
组

# submissions

提交记录，不要修改

# languages

编程语言，不要修改

# organizations

单位，对应校徽

# contest

比赛信息，不要修改

# problems

题目信息不要修改

# awards
