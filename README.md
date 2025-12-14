# SMUOJ Tools

SMUOJ (西南民族大学 在线评测系统) 工具集

## 环境要求

- Python 3.13+
- Conda 环境管理工具

## 安装步骤

### 1. 克隆项目

```bash
git clone https://github.com/PHarr-mx/SMUOJ_Tools
cd smuoj_tools
```

### 2. 创建 Conda 环境

使用项目提供的 environment.yml 文件创建环境：

```bash
conda env create -f environment.yml
```
激活环境

```bash
conda activate smuoj_tools_env
```

验证安装

```bash
python --version
# 应显示 Python 3.13.11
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
