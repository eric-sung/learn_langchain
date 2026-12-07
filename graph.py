from langgraph.graph import StateGraph
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage


# 定义状态类型
class ChatState:
    messages: list


# 创建LLM
llm = ChatOpenAI()


# 定义节点函数
def user_input(state):
    # 在实际应用中，这里会获取用户输入
    user_message = input("用户: ")
    return {"messages": state["messages"] + [HumanMessage(content=user_message)]}


def generate_response(state):
    messages = state["messages"]
    response = llm.invoke(messages)
    return {"messages": state["messages"] + [AIMessage(content=response.content)]}


# 创建图
graph = StateGraph()
graph.add_node("user_input", user_input)
graph.add_node("generate_response", generate_response)

# 添加边
graph.add_edge("user_input", "generate_response")
graph.add_edge("generate_response", "user_input")

# 设置入口节点
graph.set_entry_point("user_input")

# 编译图
app = graph.compile()

# 运行工作流
app.invoke({"messages": []})
