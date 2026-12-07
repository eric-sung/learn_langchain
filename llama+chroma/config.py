
"""配置参数 - 全部免费，零API Key"""


import os

# 路径配置
DATA_DIR = "./data" # 文档文件夹
CHROMA_PATH = "./chroma_db" # 向量库本地存储
COLLECTION_NAME = "my_knowledge" # 集合名称


# 模型配置（完全本地，无需网络）
EMBED_MODEL = "BAAI/bge-small-zh-v1.5" # 中文嵌入模型，100MB
LLM_MODEL = "llama3.2" # 或 "qwen2.5:7b"


# RAG参数
CHUNK_SIZE = 500 # 分块大小（字符）
CHUNK_OVERLAP = 50 # 块间重叠（保持上下文）
TOP_K = 3 # 检索Top 3片段