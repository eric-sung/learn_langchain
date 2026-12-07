"""
LangChain + LangGraph 学习Demo
集成智普AI GLM、Tavily搜索和LangSmith追踪
"""
import os
from typing import TypedDict, Annotated, Sequence
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END, START
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
from langchain_tavily import TavilySearch
from langsmith import traceable

# 加载环境变量
load_dotenv()


# 定义状态类型
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], "消息历史"]
    search_results: Annotated[str, "搜索结果"]


# 初始化智普AI LLM
llm = ChatOpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_API_BASE"),
    model="qwen3.8-flash",
    temperature=0.7
)

# 初始化Tavily搜索工具
search_tool = TavilySearch(
    api_key=os.getenv("TAVILY_API_KEY"),
    max_results=3
)


@traceable
def search_node(state: AgentState) -> AgentState:
    """搜索节点：使用Tavily搜索相关信息"""
    last_message = state["messages"][-1]
    print(f"\n[搜索节点] 正在搜索: {last_message.content}")
    
    # 执行搜索
    results = search_tool.invoke(last_message.content)
    
    # 提取搜索结果文本
    search_text = "\n".join([f"- {r['title']}: {r['content']}" for r in results])
    print(f"[搜索结果] 找到 {len(results)} 条结果")
    
    return {"search_results": search_text}


@traceable
def generate_node(state: AgentState) -> AgentState:
    """生成节点：使用DeepSeek生成回复"""
    messages = state["messages"]
    search_results = state.get("search_results", "")
    
    # 如果有搜索结果，添加到上下文中
    if search_results:
        context_prompt = f"""
基于以下搜索结果回答用户问题：

搜索结果：
{search_results}

用户问题：{messages[-1].content}
"""
        messages_with_context = messages[:-1] + [HumanMessage(content=context_prompt)]
        print(f"\n[生成节点] 使用搜索结果生成回复")
    else:
        messages_with_context = messages
        print(f"\n[生成节点] 直接生成回复")
    
    # 调用LLM生成回复
    response = llm.invoke(messages_with_context)
    print(f"[AI回复] {response.content}")
    
    return {"messages": messages + [response]}


def should_search(state: AgentState) -> str:
    """条件边：判断是否需要搜索"""
    last_message = state["messages"][-1]
    
    # 简单判断：如果消息包含"搜索"、"查询"等关键词，则进行搜索
    keywords = ["搜索", "查询", "查找", "最新", "新闻"]
    if any(keyword in last_message.content for keyword in keywords):
        return "search"
    return "generate"


# 构建LangGraph工作流
def build_graph():
    """构建工作流图"""
    workflow = StateGraph(AgentState)
    
    # 添加节点
    workflow.add_node("decision", decision_node)
    workflow.add_node("search", search_node)
    workflow.add_node("generate", generate_node)
    
    # 设置入口点
    workflow.set_entry_point("decision")
    # workflow.add_edge(START, "decision")

    
    # 添加条件边
    workflow.add_conditional_edges(
        "decision",
        should_search,
        {
            "search": "search",
            "generate": "generate"
        }
    )
    
    # 添加普通边
    workflow.add_edge("search", "generate")
    workflow.add_edge("generate", END)
    # workflow.set_finish_point("generate")
    
    # 编译图
    return workflow.compile()


# 决策节点（虚拟节点，用于条件判断）
def decision_node(state: AgentState) -> AgentState:
    """决策节点：直接返回状态，由条件边决定下一步"""
    return state


def main():
    """主函数：运行Demo"""
    print("=" * 60)
    print("LangChain + LangGraph 学习Demo")
    print("=" * 60)
    print("已集成:")
    print("- 智普AI GLM")
    print("- Tavily 搜索")
    print("- LangSmith 追踪")
    print("=" * 60)
    print("提示: 输入包含'搜索'、'查询'等关键词会触发搜索功能")
    print("输入 'exit' 退出程序")
    print("=" * 60)
    
    # 构建图
    app = build_graph()
    
    # 初始状态
    state = {"messages": [], "search_results": ""}
    
    while True:
        # 获取用户输入
        user_input = input("\n用户: ")
        
        if user_input.lower() in ["exit", "quit", "退出"]:
            print("再见！")
            break
        
        if not user_input.strip():
            continue
        
        # 添加用户消息到状态
        state["messages"] = state["messages"] + [HumanMessage(content=user_input)]
        
        # 执行工作流
        try:
            result = app.invoke(state)
            state = result
        except Exception as e:
            print(f"错误: {e}")
            # 重置状态
            state = {"messages": [], "search_results": ""}


if __name__ == "__main__":
    main()
