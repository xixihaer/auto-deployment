# 自动上线 Agent 操作手册

## 简介
自动上线 Agent 是一个智能辅助工具，旨在简化数据库配置的上线流程。它可以根据您的自然语言指令（例如：“把 id=100 的用户配置上线”），自动连接测试数据库，拉取符合条件的数据，并生成可执行的 INSERT SQL 脚本。

## 功能特性
- **自然语言交互**：直接使用中文描述您的需求，无需编写复杂的 SQL 查询。
- **自动 SQL 生成**：自动生成标准 INSERT 语句，包含列名和数值处理。
- **多模型支持**：支持配置 OpenAI (GPT), Google (Gemini), Aliyun (Qwen/通义千问) 等主流大模型。
- **灵活配置**：通过 YAML 文件轻松管理数据库连接和 LLM 设置。
- **支持多表操作**：一次请求可处理多个表的不同查询条件。

## 环境要求
- Python 3.8+
- 依赖包：`pandas`, `sqlalchemy`, `pymysql`, `pyyaml`, `openai`, `google-generativeai`, `dashscope`

## 安装步骤

1. **克隆或下载项目代码**到本地目录。

2. **安装依赖**：
   在项目根目录下运行以下命令：
   ```bash
   pip install -r requirements.txt
   ```

## 配置说明

在使用前，请修改 `config.yaml` 文件以匹配您的环境。

```yaml
database:
  host: "localhost"       # 数据库主机地址
  port: 3306              # 数据库端口
  user: "root"            # 数据库用户名
  password: "password"    # 数据库密码
  database: "test_db"     # 数据库名称
  adapter: "mysql"        # 数据库类型 (mysql 或 sqlite)

llm:
  provider: "openai"      # 模型提供商: openai, qwen, gemini
  api_key: "your_api_key" # 您的 API Key
  model_name: "gpt-4"     # 使用的模型名称
  base_url: "..."         # (可选) 自定义 API 端点
```

### 模型配置示例

**OpenAI:**
```yaml
llm:
  provider: "openai"
  api_key: "sk-..."
  model_name: "gpt-4"
```

**通义千问 (Qwen):**
```yaml
llm:
  provider: "qwen"
  api_key: "sk-..."
  model_name: "qwen-turbo"
```

**Google Gemini:**
```yaml
llm:
  provider: "gemini"
  api_key: "AIza..."
  model_name: "gemini-pro"
```

## 使用指南

1. **启动程序**：
   在终端运行：
   ```bash
   python main.py
   ```

2. **输入指令**：
   程序启动后，会提示您输入请求。您可以输入类似以下的指令：
   - “导出 users 表中 id=1 的数据”
   - “把 config 表中 type='system' 的配置和 users 表中 id 大于 100 的数据生成上线脚本”
   - “导出 tableA, tableB, tableC 的所有数据” (批量全表导出)
   - “导出 tableA 和 tableB 中 id=5 的数据” (多表相同条件)

3. **查看结果**：
   程序会自动分析您的请求，查询数据库，并在控制台打印生成的 SQL 脚本。

4. **保存文件**：
   程序会询问是否保存脚本。输入 `y` 并指定文件名（默认为 `deploy.sql`）即可保存到本地。

## 常见问题

- **无法连接数据库？**
  - 请检查 `config.yaml` 中的 host, port, user, password 是否正确。
  - 确保您的机器可以访问目标数据库网络。

- **LLM 解析失败？**
  - 请检查 `config.yaml` 中的 api_key 是否有效。
  - 尝试用更清晰的语言描述您的需求。

## 目录结构
- `main.py`: 程序入口
- `agent.py`: 核心逻辑 Agent
- `db_utils.py`: 数据库操作工具
- `llm_utils.py`: 大模型接口封装
- `config.yaml`: 配置文件
- `requirements.txt`: 依赖列表
