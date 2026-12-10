# ZPure Agent

> 一个独特的可自定义扩展工具的极简 Agent 框架

##  这是什么？

ZPure Agent 是一个创新的 AI Agent 框架，它的核心特点是：

**不依赖 Function Calling**  
采用 Markdown + JSON 的方式实现工具调用，支持任何兼容 OpenAI 格式的 AI 模型。

**零配置扩展工具**  
只需 3 个文件（`define.json`、`tool.py`、`__init__.py`）就能添加新工具，无需修改核心代码。

**前后端分离**  
返回原始的结构化会话数据，让你的前端可以自由地渲染和展示对话过程。

**生产就绪**  
支持会话持久化、Docker 部署、环境变量配置，可直接用于生产环境。

---

##  核心特性

### 创新的工具调用机制

传统 Agent 使用 Function Calling：
```json
{"function_call": {"name": "read", "arguments": "{\"path\":\"file.txt\"}"}}
```

ZPure Agent 使用 Markdown：
```markdown
```read
{
    "path": "file.txt"
}
\```
```

**优势**：
- 不依赖模型的 Function Calling 能力
- 格式清晰，易于调试
- 支持更多 AI 模型

### 极简的工具扩展

添加新工具只需 3 步：

1. **创建工具目录** `tools/your-tool/`
2. **定义工具** 编写 `define.json` 和 `tool.py`
3. **重启服务** 工具自动加载

无需修改核心代码，无需注册，无需配置。

### 完整的 Agent 实现

- ✅ ReAct 循环（Reasoning-Action-Observation）
- ✅ 多轮对话与上下文保持
- ✅ 工具自动编排
- ✅ 会话持久化
- ✅ 错误处理与重试

---

##  快速开始

### 1. 安装

```bash
# 克隆项目
git clone <repo-url>
cd zpure-agent

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置

```bash
# 复制配置模板
cp config.yaml.example config.yaml

# 编辑配置，填入你的 API Key
vim config.yaml
```

或使用环境变量：
```bash
export ZPURE_API_KEY=your-api-key
export ZPURE_MODEL_ID=gpt-4
```

### 3. 启动

```bash
python main.py
```

### 4. 测试

**使用交互式 CLI：**
```bash
python test_cli.py
```

**或调用 API：**
```bash
# 创建会话（指定工作目录）
curl -X POST http://localhost:5000/chat/create \
  -H "Content-Type: application/json" \
  -d '{"work_dir": "./workspace"}'

# 发送消息
curl -X POST http://localhost:5000/chat/{session_id} \
  -H "Content-Type: application/json" \
  -d '{"message": "你好"}'
```

---

## 📚 完整文档

详细的使用说明请查看：[docs/guide.md](docs/guide.md)

包含：
-  部署指南（本地、Docker、生产环境）
-  API 接口完整说明
-  配置说明（三层配置系统）
-  自定义工具开发教程
-  常见问题

---


##  自定义工具示例

创建一个 HTTP 请求工具：

**1. 定义工具** (`tools/http/define.json`)
```json
{
    "tool-name": "http",
    "description": "发送 HTTP 请求",
    "parameters": [
        {"name": "url", "type": "string", "explanation": "请求URL"}
    ],
    "results": [
        {"name": "status_code", "type": "number", "explanation": "状态码"},
        {"name": "content", "type": "string", "explanation": "响应内容"}
    ]
}
```

**2. 实现工具** (`tools/http/tool.py`)
```python
import requests

def execute(params):
    response = requests.get(params.url)
    
    class Result:
        def __init__(self):
            self.status_code = response.status_code
            self.content = response.text
            self.error = None
    
    return Result()
```

**3. 复制初始化文件**
```bash
cp tools/bash/__init__.py tools/http/
```

**4. 重启服务** - 工具自动加载！

---

##  Docker 部署

```bash
# 配置
cp .env.example .env
vim .env

# 启动
docker-compose up -d

# 查看日志
docker-compose logs -f
```

---

##  技术栈

- **框架**: FastAPI + Uvicorn
- **异步**: asyncio + httpx
- **配置**: YAML + python-dotenv
- **部署**: Docker + Docker Compose

---


##  适用场景

-  构建自定义 AI 助手
-  为现有项目添加 Agent 能力
-  作为 Agent 服务的后端


---

##  License

MIT License - 详见 [LICENSE](LICENSE)

---

##  作者

ZHIHAO(zzh347)

---


