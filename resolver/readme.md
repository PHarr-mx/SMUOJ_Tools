# resolver

## 使用方法

### 环境要求

- Resolver：Java 17 或更高版本
- `fix_resolver_2026.py`：Python 3
- 以下命令均在 `resolver` 目录下执行

### 1. 生成 2026 比赛数据

先准备原始事件流文件，默认位置为：

```text
data_2026/event-feed.ndjson
```

然后在 `args_2026.json` 中配置：

- `raw-event-feed`：原始事件流路径
- `new-event-feed`：输出事件流路径
- `skip`：需要排除的选手显示名
- `team_major`：选手姓名与专业映射

生成处理后的 Resolver 数据：

```bash
python3 fix_resolver_2026.py --input data_2026/event-feed.ndjson --output cdp_2026/event-feed.ndjson
```

Windows 使用：

```bat
python fix_resolver_2026.py --input data_2026\event-feed.ndjson --output cdp_2026\event-feed.ndjson
```

也可以只修改 `args_2026.json` 后直接运行：

```bash
python3 fix_resolver_2026.py
```

命令行中的 `--input`、`--output` 会覆盖配置文件；命令行相对路径基于当前工作目录，配置文件中的相对路径基于配置文件所在目录。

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
