"""RAG引擎 - 封装所有逻辑"""
import os

import chromadb
from config import *
from llama_index.core import (VectorStoreIndex, SimpleDirectoryReader, Settings, StorageContext, Document)
from llama_index.core.node_parser import SentenceSplitter
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.llms.ollama import Ollama
from llama_index.core import SimpleDirectoryReader


class RAGEngine:

    def __init__(self):

        """初始化：加载模型、连接数据库"""
        print("🚀 正在初始化RAG引擎...")  # 1. 配置本地嵌入模型（首次会自动下载，约100MB）
        print(f"📥 加载嵌入模型: {EMBED_MODEL}")
        Settings.embed_model = HuggingFaceEmbedding(model_name=EMBED_MODEL, trust_remote_code=True
                                                    )
        # 2. 配置本地大模型（Ollama）
        print(f"🤖 连接Ollama模型: {LLM_MODEL}")
        Settings.llm = Ollama(model=LLM_MODEL, request_timeout=120.0, temperature=0.7)  # 创造性 vs 确定性平衡

        # 3. 连接ChromaDB（本地文件，无需服务器）

        print(f"💾 连接向量数据库: {CHROMA_PATH}")

        self.chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)
        self.collection = self.chroma_client.get_or_create_collection(name=COLLECTION_NAME,
                                                                      metadata={"hnsw:space": "cosine"})  # 余弦相似度

        self.vector_store = ChromaVectorStore(chroma_collection=self.collection)  # 4. 构建或加载索引
        self.index = self._build_index()

        print("✅ 初始化完成！\n")

    def _build_index(self):
        """构建或加载向量索引"""
        storage_context = StorageContext.from_defaults(vector_store=self.vector_store)  # 检查是否已有数据
        if self.collection.count() > 0:
            print(f"📚 发现已有索引，加载 {self.collection.count()} 条记录")
            return VectorStoreIndex.from_vector_store(vector_store=self.vector_store, storage_context=storage_context)
            # 新建索引

        print("🆕 创建新索引...")
        if not os.path.exists(DATA_DIR) or not os.listdir(DATA_DIR):
            raise FileNotFoundError(f"请先将文档放入 {DATA_DIR} 文件夹")  # 加载文档（自动识别PDF/Word/TXT）
        print(f"📂 正在读取文档...")
        documents = SimpleDirectoryReader(
            DATA_DIR, required_exts=[".pdf", ".docx", ".doc", ".txt", ".md"], filename_as_id=True
        ).load_data()
        print(f" 找到 {len(documents)} 个文件")
        # 设置文档处理管道

        parser = SentenceSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP, paragraph_separator="\n\n")
        # 构建索引（自动分块、嵌入、存储）

        index = VectorStoreIndex.from_documents(documents, storage_context=storage_context, transformations=[parser], show_progress=True)
        print(f"✅ 索引创建完成，共 {self.collection.count()} 个片段")

        return index

    def query(self, question: str) -> dict:
        """查询知识库"""
        # 配置检索器
        retriever = self.index.as_retriever(similarity_top_k=TOP_K, vector_store_query_mode="default")  # 创建查询引擎
        query_engine = self.index.as_query_engine(retriever=retriever, response_mode="compact",  # 紧凑模式，节省token
                                                  verbose=False)  # 执行查询
        print(f"🔍 查询: {question}")

        response = query_engine.query(question)
        return {
            "answer": str(response),
            "sources": [node.node.metadata.get("file_name", "未知") for node in response.source_nodes],
            "chunks": [node.text[:200] + "..." for node in response.source_nodes]
        }

    def add_document(self, file_path: str):
        """动态添加单个文档"""
        documents = SimpleDirectoryReader(input_files=[file_path]).load_data()
        for doc in documents:
            self.index.insert(doc)
        print(f"✅ 已添加: {os.path.basename(file_path)}")

    def get_stats(self):
        """获取知识库统计"""
        return {"文档片段数": self.collection.count(), "嵌入模型": EMBED_MODEL, "大模型": LLM_MODEL,
                "存储路径": os.path.abspath(CHROMA_PATH)
                }
