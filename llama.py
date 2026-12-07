# from llama_index.core import VectorStoreIndex, SimpleDirectoryReader
#
# # 1. 加载文档（支持 PDF, TXT, Markdown, Word...）
# documents = SimpleDirectoryReader("./data").load_data()
#
# # 2. 构建索引
# index = VectorStoreIndex.from_documents(documents)
#
# # 3. 创建查询引擎
# query_engine = index.as_query_engine()
#
# # 4. 问答！
# response = query_engine.query("这份文档的主要观点是什么？")
# print(response)


# app.py
import os
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader
from llama_index.llms.openai import OpenAI
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.embeddings.dashscope import DashScopeEmbedding
from llama_index.llms.dashscope import DashScope, DashScopeGenerationModels
from llama_index.llms.openai_like import OpenAILike
from llama_index.readers.dashscope.base import DashScopeParse
from llama_index.readers.dashscope.utils import ResultType
from dotenv import load_dotenv
from llama_index.core import Settings
import chainlit as cl

# 配置LLM
# Settings.llm = OpenAI(model="gpt-4", temperature=0)
load_dotenv()
# Settings.llm = OpenAILike(
#         model="qwen3.8-flash",
#         api_base=os.getenv("DASHSCOPE_API_BASE"),
#         api_key=os.getenv("DASHSCOPE_API_KEY"),
#         temperature=0,
#         is_chat_model=True
#     )
Settings.llm = DashScope(
        model="qwen3.8-flash",
        api_base=os.getenv("DASHSCOPE_API_BASE"),
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        temperature=0.7,
        is_chat_model=True
    )

# 配置嵌入模型使用同一个服务商（文档向量化）
Settings.embed_model = DashScopeEmbedding(
    api_key=os.getenv("DASHSCOPE_API_KEY"),  # 通常与LLM使用相同密钥
    api_base=os.getenv("DASHSCOPE_API_BASE"),  # 与LLM保持同一服务商
    model="qwen3.7-text-embedding-flash"  # 嵌入模型名称（需服务商支持）
)

# 加载并索引知识库
documents = SimpleDirectoryReader("./data").load_data()


# file = [
#     # 需要解析的文件，支持pdf,doc,docx，请替换为您的文件路径
#     "path/to/your_file.pdf",
# ]
# # 解析文件
# parse = DashScopeParse(result_type=ResultType.DASHSCOPE_DOCMIND)
# documents = parse.load_data(file_path=file)
#
# # 第二种方式：使用文档解析器解析一个文件夹内指定类型的文件
# from llama_index.core import SimpleDirectoryReader
# parse = DashScopeParse(result_type=ResultType.DASHSCOPE_DOCMIND)
# # 定义不同文档类型的解析器
# file_extractor = {".pdf": parse, '.doc': parse, '.docx': parse}
# # 读取文件夹，提取和解析文件信息
# documents = SimpleDirectoryReader(
#     "your_folder", file_extractor=file_extractor
# ).load_data(num_workers=1)

index = VectorStoreIndex.from_documents(documents)

# 创建聊天引擎
chat_engine = index.as_chat_engine(
    system_prompt="""
    你是一个企业知识库助手，只能根据提供的文档回答问题。
    如果文档中没有相关信息，请明确告知用户。
    回答要专业、简洁、有条理。
    """
)

# chainlit run app.py
# 访问 http://localhost:8000 即可使用！


@cl.on_message
async def main(message: cl.Message):
    response = await cl.make_async(chat_engine.chat)(message.content)
    await cl.Message(content=str(response)).send()


@cl.step(type="tool")
async def tool():
    # Fake tool
    await cl.sleep(2)
    return "There have not tools yet,this message is fake from server :Response from the tool!"
