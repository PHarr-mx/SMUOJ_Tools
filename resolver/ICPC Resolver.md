# 简介

ICPC Resolver 是一个用于图形化动画展示竞赛结果的工具。它以一种引人入胜的方式展示竞赛最后阶段提交的运行结果，并最终揭晓获奖队伍。

Resolver 的概念最初由瑞典皇家理工学院（KTH）的 Fredrik Niemelä 和 Mattias de Zalenski 提出，而 ICPC Tools 中的 Resolver 实现则由 Tim deBoer 开发。

Resolver 专为“冻结记分板”的竞赛设计——即在竞赛结束前的一段时间内，提交的运行结果不会显示在记分板上（这些运行通常标记为“待处理”）。Resolver 通过逐步“解析”（resolving）这些待处理运行，动态展示竞赛排名变化，并呈现各类奖项获得者。

启动后，Resolver 首先显示一个欢迎画面（splash screen）。按下任意键或点击鼠标，将显示记分板冻结时刻的排名；再次按键/点击，画面将滚动至排名底部；再下一次操作将启动“解析”过程：从底部开始向上扫描，寻找在冻结期间有未处理提交的队伍。

每个待处理运行将被“解析”为“正确”（Yes）或“错误”（No）。若结果为正确，该队伍将动态地向上移动到其新的排名位置。

默认情况下，Resolver 在遇到“值得关注”的情况时会暂停——例如首次解出某题（First-to-Solve）、某个“组别”或“区域”冠军、或金银铜奖获得者。此时 Resolver 将切换至一个专门的奖项屏幕，显示队伍名称、徽标和照片（如 CDS 提供），并附上奖项说明。颁奖完成后，点击即可返回 Resolver 主界面，继续解析流程。

Resolver 提供多种选项，包括调节运行速度、控制“单步执行”、配置需展示的奖项类别，以及支持多赛场同步操作等。

# 运行模式

Resolver 有两种基本运行模式：独立模式（standalone）和分布式模式（distributed）。
独立模式：Resolver 在单台机器上运行，输出直接显示在本地屏幕上。通常连接投影仪，供观众观看解析过程。操作者通过键盘/鼠标控制流程（如下一步、展示奖项等）。适用于单一赛场的竞赛。
分布式模式：Resolver 在多台机器上协同运行：
一台机器作为主控端（presenter client），由竞赛管理员操作，控制整个解析流程；
一台机器运行 CDS 服务器（Contest Data Server）；
一台或多台机器作为观众端（viewer clients），仅显示当前状态。

服务器首先启动并监听客户端连接；主控端和观众端通过 HTTPS 连接到服务器。

分布式模式适用于多地点联合竞赛，或管理员希望看到不同于观众的视图（例如，主控端可显示额外信息：“若此题通过，该队将跃升至第3名”）。此类额外信息仅在主控端可见，观众端仅显示标准 Resolver 画面。

根据 CDS 和 Contest API 的访问角色要求：
主控端需具备 admin 角色；
所有客户端（包括观众端）需具备 blue 访问权限。

所有客户端均会下载最终竞赛数据，内部“回滚”至冻结时刻，然后计算从冻结状态到最终结果的解析步骤序列。主控端通过发送“步数”来驱动所有客户端的 UI 同步。

注意：由于需要 blue 权限，Resolver 客户端凭证应仅提供给可信工作人员，或在最后一刻才分发。

# 输入数据源

Resolver 可与任何符合 Contest API 规范 的竞赛控制系统（CCS）或 Contest Data Server（CDS）配合使用。已知兼容的系统包括：Contest Data Server、DOMjudge、PC²、Kattis 等。

Resolver 支持三种输入源：
竞赛包文件夹（Contest Package folder）
Contest API 服务器地址
事件流 JSON 文件（event feed file）
若首参数为文件夹路径，Resolver 将按 Contest Package 规范读取数据；
若为首参数为文件路径，则视为 event feed JSON 文件；
若为首参数为 URL，则连接 Contest API 动态获取数据。

使用 Contest Package 或 Contest API（而非简单 event feed 文件）的优势在于：可提供额外信息，如队伍 Logo 或照片（见上图示例）。

注意：Resolver 要求竞赛必须已被“最终确认”（finalized）。这是 CCS 中的一个操作，表示竞赛已结束且结果完整无误。

# 使用 Resolver

安装
从 [ICPCTools 官网](https://icpctools.org) 下载 Resolver 发行包，解压至任意目录。Resolver 本身是一组 Java 程序，发行包含所有必要依赖库（但需系统已安装 Java 17 或更高版本）。

运行
发行包包含启动脚本：
Windows：resolver.bat
macOS / Linux：resolver.sh

脚本需从 Resolver 主目录运行，并接受命令行参数以控制行为。

第一个参数为竞赛数据源（文件夹、URL 或文件）。若为 URL，其后可选（建议）提供用户名和密码。

其他参数须以 --（两个短横线）开头。部分参数互斥。

命令行选项

分布式模式命令
用于连接 CDS 并协调多客户端。
运行时需至少一个 admin 账号 的客户端作为主控端；
可连接多个 staff 账号 的观众端；
其他账号类型无法连接（因无权访问冻结期间的提交结果）。

注意：影响解析逻辑的选项（如 --singleStep、--judgeQueue）必须在所有客户端保持一致；仅影响显示的选项（如是否显示额外信息）可不同。

此类功能仅在连接 CDS 时可用，通用 Contest API 服务器不支持。

控制命令（适用于独立或分布式模式）
分布式模式下，多数选项仅对主控端有效（如 --speed）。
--info  
  显示每个待处理运行的附加信息。
--speed <speedFactor>  
  调节解析速度。speedFactor 为小数百分比：  
<1：减速（如 0.5 表示半速）  

>1：加速（如 2 表示两倍速）
--singleStep [<startRow>]  
  从指定排名开始启用“单步模式”（每步需手动确认）。  
  若省略 startRow，则全程单步。
--rowDisplayOffset <numRows>  
  默认奖牌获得者显示在屏幕底部。此选项可将其上移若干行，避免被舞台上领奖人员遮挡（如世界总决赛常用 --rowDisplayOffset 4）。
--file <file>  
  从文件加载命令行选项（每行一个选项）。
--display <num>  
  指定全屏显示的显示器编号（1=主屏，2=副屏等）。
--display_name <template>  
  自定义队伍名称显示格式，支持以下占位符：
{team.display_name}：队伍显示名（如无则用 team.name）
{team.name}：队伍名
{org.name}：机构简称（如 “UBC”）
{org.formal_name}：机构全称（如 “University of Toronto”）

  示例：
  --display_name "{team.name} ({org.name})"
  --display_name "{org.formal_name}"
  --display_name "{org.formal_name} ({team.name})"
--test  
  允许对未完成的竞赛运行 Resolver（自动丢弃未判题提交）。
--pause <#>  
  从指定“暂停点”（点击次数）启动，便于测试或快速跳转至奖牌环节。
--light  
  启用浅色模式（白底配色）。
--help  
  显示帮助信息。

键盘快捷键（运行时）
快捷键 | 功能
--------|------
Ctrl-Q 或 Ctrl-Esc | 退出 Resolver
空格 或 f | 前进一步
r 或 b | 后退一步
0 | 重启（回到开头）
2 | 快进（跳过延迟）
1 | 快退（跳过延迟）
+ 或 = | 加速（增大延迟因子）
- 或 _ | 减速（减小延迟因子）
i | 切换显示附加信息（同 --info）
命令行示例

resolver.bat https://169.254.80.194:8443 admin adm1n --speed 1.3 --rowDisplayOffset 4 --info
以主控端模式连接 CDS，使用指定凭据，速度提升 30%，并显示附加信息。

resolver.bat https://169.254.80.194:8443 client cl1ent
以观众端模式连接 CDS，受主控端控制，仅显示标准画面。

resolver.bat c:\events.json --singleStep 999
独立模式，从本地文件读取数据，全程单步执行。

resolver.bat c:\contests\pacnw
独立模式，从竞赛包文件夹读取数据（含 Logo、照片等）。

resolver.bat --help
显示帮助信息。

# 奖项（Awards）

除动态解析排名外，Resolver 可配置展示多种奖项。当一支队伍达到其最终排名（无更多待处理提交，且无法再上升）时，若其符合任一启用的奖项条件，Resolver 将在下次点击时暂停并切换至“奖项屏幕”。

奖项内容取决于 Resolver 的奖项配置及可用数据（如是否连接 CDS 获取照片）。

注意：奖项仅在队伍达到最终位置后才显示。Resolver 会累积该队所有符合条件的奖项，并一次性展示。

默认奖项配置
默认配置模拟 ICPC 世界总决赛：
奖牌：前 12 名获奖  
第 1–4 名：金牌  
第 5–8 名：银牌  
第 9–12 名（或更多）：铜牌（裁判可酌情增加）
区域冠军（Regional Champion）：  
  每个 ICPC 区域（共 6 个：北美、拉丁美洲、欧洲、亚洲、非洲与中东、南太平洋）排名第一的队伍获奖。

注：许多竞赛使用“组别”（group）代替“区域”，如按学历分“高中组”、“本科组”等。Resolver 中“group”与“region”通用。
首次解题奖（First-to-Solve, FTS）：  
冻结前的 FTS 奖项通常在 Resolver 启动前已颁发；
仅冻结后的 FTS 奖项会在 Resolver 解析过程中触发奖项屏幕。

综上，默认情况下，Resolver 会在以下情况触发奖项屏幕：
获得金/银/铜牌；
成为所在组别/区域冠军；
获得冻结后的首次解题奖。

奖项屏幕将列出所有符合条件的奖项，并显示队伍名称、学校、照片（如有）。

自定义奖项配置

若竞赛奖项结构不同于默认设置，可通过 奖项预处理器（Award Generator, AG）生成增强版事件流文件。

AG 位于 Resolver 发行包根目录，脚本名为：
Windows：awards.bat
Linux/macOS：awards.sh

命令行配置方式
awards events.json [options...]
若无参数，启动图形界面；
若有参数，首参数必须是 event feed 文件名，后续为选项；
至少需指定一个奖项选项，否则报错。

输出文件名自动为 原文件名-awards.json。

可用选项：
--medals <lastGold> <lastSilver> <lastBronze>  
  指定金银铜牌的最后名次。  
  例：--medals 2 4 7 → 1–2 金，3–4 银，5–7 铜。
--rank <number>  
  为前 N 名队伍配置“排名奖”。  
  例：--rank 10 → 前 10 名获奖。
--group <num>  
  当前版本仅支持 --group（即每组第一名获奖）。
--firstPlaceCitation "text"  
  自定义第一名奖项文字（替换默认的 “World Champions”）。
--fts <beforeFreezeBoolean> <afterFreezeBoolean>  
  控制是否生成冻结前/后的 FTS 奖项。  
  例：--fts false true → 仅显示冻结后的 FTS 奖。
--scoreboard <filename>  
  生成 JSON 格式记分板文件。

图形界面配置方式
运行 awards（无参数）启动 GUI。
选择数据源（竞赛包 / API / event 文件）并加载；
主界面显示各队最终排名、组别、解题数等，“Awards” 列初始为空；
使用右上角 “Add Awards” 面板添加奖项。

组别奖（Group Awards）
默认每组 1 个奖项（“组冠军”）；
可修改为每组前 N 名获奖；
引用文本不可在此修改（需后续编辑）。

排名奖（Rank Awards）
默认仅第 1 名；
可设为前 N 名。

奖牌奖（Medal Awards）
默认读取 CCS 中的奖牌设置（如世界总决赛的 4-4-4）；
当前 GUI 版本不支持修改奖牌数量（需用命令行 --medals）。

首次解题奖（FTS）
可勾选是否在奖项屏幕显示队伍照片和引用文本；
不支持修改 FTS 触发逻辑。

世界总决赛快捷配置
点击 “World Finals...” 按钮，一键应用世界总决赛默认奖项配置。

编辑单支队伍奖项
在主界面选中某队，点击 “Edit”：
可修改每类奖项的“引用文本”（citation）；
可删除某类奖项；
可取消勾选“显示奖项屏幕”（Resolver 仍会暂停，但不跳转）。

保存配置
点击 “Save...” 将增强版 event feed 保存为 JSON 文件。
若 Resolver 使用本地 event 文件，请指定此新文件；
若使用 CDS 或竞赛包，需将新文件覆盖原 event-feed.json，并重启 CDS。

附注

Resolver 与 Award Generator 基于 Java，可在任何支持 Java 的平台运行。

但 Resolver 重度依赖图形渲染，在 Linux 上的图形驱动兼容性较差。我们建议：
图形客户端（独立/主控/观众端）优先使用 Windows 或 macOS；
CDS 服务器可在 Linux 上稳定运行。

实际效果可能因环境差异而有所不同。

如需进一步帮助，请参考 [ICPCTools 官网文档](https://icpctools.org)。

