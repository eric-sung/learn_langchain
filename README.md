# LangChain + LangGraph 学习Demo

这是一个用于学习LangChain和LangGraph的简单Demo项目，集成了DeepSeek LLM、Tavily搜索和LangSmith追踪功能。

## 项目结构

```
learn_langchain/
├── .env                    # 环境变量配置文件
├── requirements.txt        # Python依赖包
├── demo.py                 # 核心Demo代码
├── run.py                  # 快捷入口文件
├── graph.py                # 旧的示例文件（可忽略）
├── README.md              # 项目说明文档
└── venv/                  # Python虚拟环境
```

## 核心技术栈

### 1. LangChain
- **langchain-core**: LangChain核心库
- **langchain-deepseek**: DeepSeek LLM集成
- **langchain-tavily**: Tavily搜索工具集成
- **langsmith**: LangSmith追踪和监控

### 2. LangGraph
- **langgraph**: 用于构建有状态的多步骤AI应用

### 3. 其他依赖
- **pydantic**: 数据验证
- **python-dotenv**: 环境变量管理
- **matplotlib**: 数据可视化
- **seaborn**: 统计数据可视化
- **pandas**: 数据处理
- **pymysql**: MySQL数据库连接
- **scikit-learn**: 机器学习库

## 环境配置

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

在`.env`文件中配置以下API密钥：

```env
DEEPSEEK_API_KEY=your_deepseek_api_key
TAVILY_API_KEY=your_tavily_api_key
LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_PROJECT="langchain-demo"
```

## 核心代码说明

### demo.py - 主要功能模块

#### 1. 状态定义 (AgentState)

```python
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], "消息历史"]
    search_results: Annotated[str, "搜索结果"]
```

- **messages**: 存储对话历史，包含用户消息和AI回复
- **search_results**: 存储Tavily搜索的结果

#### 2. 核心节点

**搜索节点 (search_node)**
- 使用Tavily搜索工具获取实时信息
- 当用户输入包含"搜索"、"查询"等关键词时触发
- 返回格式化的搜索结果

**生成节点 (generate_node)**
- 使用DeepSeek LLM生成回复
- 如果有搜索结果，会将搜索结果作为上下文
- 使用`@traceable`装饰器进行LangSmith追踪

#### 3. 条件边 (should_search)

```python
def should_search(state: AgentState) -> str:
    """判断是否需要搜索"""
    keywords = ["搜索", "查询", "查找", "最新", "新闻"]
    if any(keyword in last_message.content for keyword in keywords):
        return "search"
    return "generate"
```

- 根据用户输入的关键词决定是否触发搜索
- 实现智能路由功能

#### 4. 工作流图构建

```
用户输入 → 决策节点 → [条件判断] → 搜索节点 → 生成节点 → 结束
                              ↓
                         直接生成
```

## 运行Demo

### 方式1: 使用快捷入口（推荐）

```bash
python run.py
```

### 方式2: 直接运行

```bash
python demo.py
```

## 使用示例

### 对话示例

```
用户: 你好
[生成节点] 直接生成回复
[AI回复] 你好！我是基于DeepSeek的AI助手，有什么可以帮助你的吗？

用户: 搜索最新的AI技术新闻
[搜索节点] 正在搜索: 搜索最新的AI技术新闻
[搜索结果] 找到 3 条结果
[生成节点] 使用搜索结果生成回复
[AI回复] 根据搜索结果，最新的AI技术新闻包括...

用户: exit
再见！
```

### 功能说明

1. **普通对话**: 直接使用DeepSeek LLM生成回复
2. **智能搜索**: 输入包含"搜索"、"查询"等关键词时，自动调用Tavily搜索
3. **上下文增强**: 搜索结果会作为上下文传递给LLM，提高回答准确性
4. **LangSmith追踪**: 所有LLM调用都会被追踪，可在LangSmith平台查看

## LangSmith追踪

启用LangSmith追踪后，可以在 https://smith.langchain.com 查看详细的执行日志：

- 查看每次LLM调用的输入输出
- 监控工作流执行路径
- 分析性能指标
- 调试和优化应用

## 学习要点

### LangChain核心概念

1. **Messages**: 消息类型（HumanMessage, AIMessage, SystemMessage）
2. **Chains**: 链式调用多个组件
3. **Tools**: 外部工具集成（如Tavily搜索）
4. **Tracing**: 使用LangSmith进行追踪和监控

### LangGraph核心概念

1. **State**: 状态管理，定义工作流中的数据结构
2. **Nodes**: 节点函数，处理状态并返回更新
3. **Edges**: 边，定义节点之间的连接关系
4. **Conditional Edges**: 条件边，根据状态动态选择下一个节点
5. **Graph Compilation**: 编译图生成可执行的应用

## 扩展建议

1. **添加更多工具**: 集成数据库查询、API调用等工具
2. **复杂工作流**: 构建多轮对话、分支决策等复杂流程
3. **记忆功能**: 添加长期记忆，记住用户偏好
4. **RAG实现**: 结合向量数据库实现检索增强生成
5. **多Agent协作**: 构建多个Agent协作的系统

## 常见问题

### Q: API密钥如何获取？

- **DeepSeek**: 访问 https://platform.deepseek.com/
- **Tavily**: 访问 https://tavily.com/
- **LangSmith**: 访问 https://smith.langchain.com/

### Q: 为什么搜索不工作？

检查`.env`文件中的`TAVILY_API_KEY`是否正确配置。

### Q: 如何查看LangSmith追踪？

确保`.env`中配置了正确的`LANGSMITH_API_KEY`，然后访问LangSmith平台。

## 许可证

MIT License
