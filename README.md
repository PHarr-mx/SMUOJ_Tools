# SMUOJ Tools

SMUOJ (西南民族大学 在线评测系统) 工具集

## 环境要求

- Python 3.11+（推荐 3.11/3.12）
- Conda 环境管理工具

## 安装步骤

### 1. 克隆项目

```bash
git clone https://github.com/PHarr-mx/SMUOJ_Tools
cd smuoj_tools
```

### 2. 创建 Conda 环境（按操作系统）

项目提供跨平台脚本，默认环境名为 `smuoj_tools`，默认 Python 版本为 3.12，可通过环境变量/参数调整。依赖文件位于 `scripts/requirements.txt`，可通过 `REQ_FILE` 指定其他路径。

- macOS：
  ```bash
  bash scripts/setup_macos.sh
  # 或自定义版本/环境名/依赖文件：
  # ENV_NAME=smuoj_tools_dev PY_VER=3.12 REQ_FILE=/path/to/requirements.txt bash scripts/setup_macos.sh
  ```

- Ubuntu / 其他 Linux：
  ```bash
  bash scripts/setup_ubuntu.sh
  # 自定义示例：
  # ENV_NAME=smuoj_tools_dev PY_VER=3.12 REQ_FILE=/path/to/requirements.txt bash scripts/setup_ubuntu.sh
  ```

- Windows（cmd；可在 PowerShell 中用 `cmd /c` 调用）：
  ```cmd
  scripts\setup_windows.bat
  rem 自定义示例（cmd 一行）：
  rem set ENV_NAME=smuoj_tools_dev && set PY_VER=3.12 && set REQ_FILE=C:\path\to\requirements.txt && scripts\setup_windows.bat
  ```

```bash
python --version
# 应显示 Python 3.12.x（或你指定的 PY_VER）
```

如果你已经创建了环境，需要更新环境可以使用
```bash
conda env update -f environment.yml --prune
```

## 使用方法

### get_all_user 工具

**注意：此工具需要在服务器端运行，因为它需要访问服务器上的配置文件。**

#### 功能说明

`get_all_user.py` 用于从 SMUOJ 系统的 MongoDB 数据库中导出所有用户信息，包括用户的基本信息、注册时间等。

#### 使用步骤

1. **确保在服务器端运行**（需要访问 `/root/.hydro/config.json` 配置文件）

2. **运行脚本**：

```bash
conda run -n smuoj_tools_env python db_tools/get_all_user.py
```

#### 输出说明

- 脚本会连接到 MongoDB 数据库并获取所有用户数据
- 将完整用户信息保存到 `all_users.json` 文件中
- 在控制台显示用户总数和前3个用户的详细信息预览





### 批量用户生成工具(generate_contest_users)

**注意：此工具需要在服务器端运行，因为它需要访问服务器上的配置文件。**

#### 功能说明

`generate_contest_users.py` 是为 2025 SMUPC 现场赛 设计的自动化工具，可根据报名表和场地配置文件批量生成一次性 Hydro 用户账号，并输出符合 Hydro 系统要求的用户导入格式。
主要特性
📊 智能座位分配：根据场地容量自动分配座位，支持多种分配策略（保持原序、校内优先、校外优先）

🔐 安全随机生成：生成全局唯一的用户名、8位数字邮箱和强密码

📁 多格式输出：生成 Hydro 可导入的 TSV 文件 + 现场座位表 CSV

🏫 校内外区分：自动识别校内外选手，校外选手会标注"（打星）"

✅ 完整验证：包含容量验证、格式检查、唯一性保证等

#### 使用步骤

1. **准备输入文件**
报名表 (registrations.csv)：
name,school,student_id,is_internal
张三,计算机科学与技术2101,20210001,true
李四,软件工程2102,20210002,true
王五,成都信息工程大学,,false

场地配置 (venue_config.yaml)：
contest_prefix: "2025smupc"
venues:
  - name: "bs330"
    capacity: 30
  - name: "bs420"
    capacity: 25

2. **运行脚本**：

```bash
python generate_contest_users/generate_contest_users.py
```

#### 输出说明
t
**** hydro_users.tsv（Hydro导入文件）****
格式：TSV（Tab分隔），UTF-8编码

列顺序：email、username、password、display_name、user_info

示例：

73829104@2025smupc.com	2025smupc-bs330-01	A3kl9mQ2	张三	{"group":"bs330","studentId":"20210001","school":"计算机科学与技术2101"}
****seating_plan.csv（现场座位表）****
格式：CSV，UTF-8编码

列：序号、姓名、学校/班级、场地、座号、类型

用途：打印供现场张贴，方便选手找到座位

其他输出文件
generation_stats.json：生成统计信息

user_generation.log：运行日志