# 智扫通机器人智能客服系统 - 项目文档

## 项目概述

智扫通机器人智能客服系统是一个基于大语言模型和RAG（检索增强生成）技术的智能客服系统，专门用于回答关于扫地机器人的各种问题。系统采用现代化的技术架构，提供了友好的Web界面，支持多轮对话、知识库检索、报告生成等功能。

### 主要功能

1. **智能问答**：基于RAG技术的智能问答系统，能够从知识库中检索相关信息并生成准确的回答
2. **多轮对话**：支持上下文感知的多轮对话，能够记住用户的对话历史
3. **知识库管理**：自动加载和管理PDF、TXT等格式的知识库文档
4. **报告生成**：支持生成用户使用报告，包含使用效率、耗材情况等数据分析
5. **日志监控**：提供日志分析和监控功能，便于系统维护和问题排查
6. **用户界面**：基于Streamlit的现代化Web界面，提供良好的用户体验

## 技术架构

### 整体架构

```
┌─────────────────┐
│   前端界面     │  Streamlit
│   (app.py)     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   智能体层      │  ReactAgent
│  (react_agent)  │
└────────┬────────┘
         │
    ┌────┴────┬────────────┐
    │         │            │
    ▼         ▼            ▼
┌────────┐ ┌────────┐ ┌──────────┐
│ 工具层  │ │ 中间件  │ │ RAG服务  │
│(tools) │ │(middleware)│ │(rag_service)│
└────────┘ └────────┘ └─────┬────┘
                              │
                              ▼
                       ┌──────────────┐
                       │  向量存储    │
                       │(vector_store)│
                       └──────────────┘
```

### 核心组件

#### 1. 前端界面 (app.py)

- **技术栈**：Streamlit
- **功能**：
  - 聊天界面
  - 对话历史管理
  - 常见问题快捷入口
  - 响应时间显示
  - 自定义CSS样式

#### 2. 智能体层 (src/agent/react_agent.py)

- **核心类**：ReactAgent
- **功能**：
  - 基于LangChain的智能体实现
  - 多轮对话管理
  - 工具调用协调
  - 流式响应处理

#### 3. 工具层 (src/agent/tools/agent_tools.py)

提供以下工具函数：

- **rag_summarize**：从向量存储中检索参考资料并生成总结
- **get_weather**：获取指定城市的天气信息
- **get_user_location**：获取用户所在城市
- **get_user_id**：获取用户ID
- **get_current_month**：获取当前月份
- **fetch_external_data**：从外部系统获取用户使用记录
- **fill_context_for_report**：为报告生成场景注入上下文信息

#### 4. 中间件 (src/agent/tools/middleware.py)

- **monitor_tool**：监控工具调用，记录日志
- **log_before_model**：在模型执行前输出日志
- **report_prompt_switch**：动态切换提示词，支持报告生成场景

#### 5. RAG服务 (src/rag/rag_service.py)

- **核心类**：RagSummarizeService
- **功能**：
  - 文档检索
  - 上下文构建
  - 总结生成
  - 性能优化（缓存、批量处理）

#### 6. 向量存储 (src/rag/vector_store.py)

- **核心类**：VectorStoreService
- **技术**：Chroma向量数据库
- **功能**：
  - 文档加载和分块
  - 向量化和存储
  - 相似度检索
  - MD5去重机制

#### 7. 模型工厂 (src/model/factory.py)

- **ChatModelFactory**：创建聊天模型实例
- **EmbeddingsFactory**：创建嵌入模型实例
- **支持模型**：通义千问（qwen3-max、text-embedding-v4）

#### 8. 配置管理 (src/utils/config_manager.py)

- **ConfigManager**：统一的配置管理类
- **功能**：
  - 分层配置管理
  - 热加载支持
  - 配置验证
  - 文件修改检测

#### 9. 日志分析 (src/utils/log_analyzer.py)

- **LogAnalyzer**：日志分析器
- **功能**：
  - 日志文件解析
  - 统计分析
  - 错误追踪
  - 可视化报告

## 项目结构

```
AI大模型RAG与智能体开发_Agent项目/
├── src/                          # 源代码目录
│   ├── agent/                     # 智能体相关代码
│   │   ├── tools/                # 工具函数
│   │   │   ├── agent_tools.py   # 工具定义
│   │   │   └── middleware.py   # 中间件
│   │   └── react_agent.py      # 智能体实现
│   ├── model/                    # 模型工厂
│   │   └── factory.py          # 模型创建
│   ├── rag/                      # RAG相关代码
│   │   ├── rag_service.py       # RAG服务
│   │   └── vector_store.py      # 向量存储
│   └── utils/                    # 工具函数
│       ├── config_manager.py     # 配置管理
│       ├── config_handler.py     # 配置处理器
│       ├── file_handler.py      # 文件处理
│       ├── logger_handler.py    # 日志处理
│       ├── log_analyzer.py      # 日志分析
│       ├── path_tool.py         # 路径工具
│       └── prompt_loader.py     # 提示词加载
├── config/                       # 配置文件
│   ├── agent.yml               # Agent配置
│   ├── chroma.yml             # Chroma配置
│   ├── prompts.yml            # 提示词配置
│   └── rag.yml                # RAG配置
├── data/                        # 数据文件
│   ├── external/               # 外部数据
│   │   └── records.csv       # 用户使用记录
│   ├── 扫地机器人100问.pdf
│   ├── 扫地机器人100问2.txt
│   ├── 扫拖一体机器人100问.txt
│   ├── 故障排除.txt
│   ├── 维护保养.txt
│   └── 选购指南.txt
├── logs/                        # 日志文件
├── prompts/                     # 提示词文件
│   ├── main_prompt.txt
│   ├── rag_summarize.txt
│   └── report_prompt.txt
├── tests/                       # 测试文件
│   ├── test_config_manager.py
│   ├── test_file_handler.py
│   └── test_path_tool.py
├── app.py                       # 主应用
├── log_dashboard.py             # 日志监控仪表板
└── md5.text                   # MD5记录文件
```

## 技术栈

### 核心框架

- **LangChain**：大语言模型应用开发框架
  - Agent创建和管理
  - 工具定义和调用
  - 中间件支持
  - 提示词管理

- **Streamlit**：Web应用框架
  - 聊天界面
  - 侧边栏
  - 会话状态管理
  - 自定义样式

### 向量数据库

- **Chroma**：开源向量数据库
  - 文档向量化
  - 相似度检索
  - 持久化存储

### 大语言模型

- **通义千问**：阿里云大语言模型
  - qwen3-max：聊天模型
  - text-embedding-v4：嵌入模型

### 工具库

- **PyYAML**：配置文件解析
- **pypdf**：PDF文件处理
- **plotly**：数据可视化
- **pandas**：数据处理

## 配置说明

### RAG配置 (config/rag.yml)

```yaml
chat_model_name: qwen3-max              # 聊天模型名称
embedding_model_name: text-embedding-v4   # 嵌入模型名称
```

### Chroma配置 (config/chroma.yml)

```yaml
collection_name: agent                   # 集合名称
persist_directory: chroma_db            # 持久化目录
k: 3                                  # 检索返回的文档数量
data_path: data                         # 数据文件路径
md5_hex_store: md5.text                 # MD5记录文件
allow_knowledge_file_type: ["txt", "pdf"]  # 支持的文件类型
chunk_size: 200                        # 文本分块大小
chunk_overlap: 20                      # 分块重叠大小
separators: ["\n\n", "\n", ".", "!", "?", "。", "！", "？", " ", ""]  # 分块分隔符
```

### Agent配置 (config/agent.yml)

```yaml
external_data_path: data/external/records.csv  # 外部数据路径
```

### 提示词配置 (config/prompts.yml)

```yaml
main_prompt_path: prompts/main_prompt.txt              # 主提示词路径
rag_summarize_prompt_path: prompts/rag_summarize.txt  # RAG总结提示词路径
report_prompt_path: prompts/report_prompt.txt          # 报告生成提示词路径
```

## 使用说明

### 环境要求

- Python 3.10+
- 通义千问API密钥

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行应用

1. **启动主应用**：
```bash
streamlit run app.py
```

2. **启动日志监控**：
```bash
streamlit run log_dashboard.py
```

### 功能使用

1. **智能问答**：
   - 在聊天界面输入问题
   - 系统会自动检索知识库并生成回答
   - 支持多轮对话，系统会记住上下文

2. **常见问题**：
   - 点击侧边栏的常见问题按钮
   - 快速获取常见问题的答案

3. **清除对话历史**：
   - 点击侧边栏的"清除对话历史"按钮
   - 清空当前对话记录

4. **日志监控**：
   - 访问日志监控仪表板
   - 查看系统运行状态和错误信息

## 性能优化

### 已实现的优化

1. **单例模式**：确保核心服务只创建一个实例
2. **缓存机制**：使用LRU缓存提高检索速度
3. **批量处理**：文档批量添加到向量库
4. **MD5去重**：避免重复加载相同文档
5. **上下文限制**：限制对话历史长度，提高响应速度
6. **文档分块优化**：合理的分块策略提高检索质量

### 性能指标

- 文档检索：< 1秒
- RAG总结：< 3秒
- 对话响应：< 5秒

## 扩展性

### 添加新工具

在`src/agent/tools/agent_tools.py`中添加新的工具函数：

```python
@tool(description="工具描述")
def new_tool(param: str) -> str:
    """
    工具函数描述
    """
    try:
        # 实现工具逻辑
        return result
    except Exception as e:
        logger.error(f"工具执行失败: {str(e)}")
        return "错误信息"
```

### 添加新的提示词

1. 在`prompts/`目录下创建新的提示词文件
2. 在`config/prompts.yml`中配置路径
3. 在`src/utils/prompt_loader.py`中添加加载函数

### 扩展知识库

将新的PDF或TXT文件放入`data/`目录，系统会自动加载。

## 测试

### 运行测试

```bash
python -m pytest tests/
```

### 测试覆盖

- 路径工具测试
- 配置管理测试
- 文件处理测试

## 日志管理

### 日志级别

- **INFO**：正常操作信息
- **WARNING**：警告信息
- **ERROR**：错误信息

### 日志文件

日志文件存储在`logs/`目录，按日期命名：
- `agent_YYYYMMDD.log`

### 日志分析

使用日志分析器生成统计报告：

```python
from src.utils.log_analyzer import LogAnalyzer

analyzer = LogAnalyzer()
report = analyzer.generate_report()
analyzer.print_report(report)
```

## 故障排除

### 常见问题

1. **向量库初始化失败**
   - 检查`config/chroma.yml`配置
   - 确保数据目录存在

2. **模型调用失败**
   - 检查API密钥配置
   - 确认网络连接正常

3. **文档加载失败**
   - 检查文件格式是否支持
   - 确认文件编码为UTF-8

## 贡献指南

欢迎贡献代码、报告问题或提出改进建议。

## 许可证

本项目仅供学习和研究使用。

## 联系方式

如有问题或建议，请联系项目维护者。