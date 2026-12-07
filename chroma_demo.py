from langchain_community.document_loaders import TextLoader
from langchain_community.embeddings import ModelScopeEmbeddings
from langchain_text_splitters import CharacterTextSplitter
from langchain_community.vectorstores import Chroma
import chardet

# 读取原始文档
raw_documents_sanguo = TextLoader('./mingzhu/三国演义.txt', encoding='GBK').load()
raw_documents_xiyou = TextLoader('./mingzhu/西游记.txt', encoding='GBK').load()

# 分割文档
text_splitter = CharacterTextSplitter(chunk_size=500, chunk_overlap=0)
documents_sanguo = text_splitter.split_documents(raw_documents_sanguo)
documents_xiyou = text_splitter.split_documents(raw_documents_xiyou)
documents = documents_sanguo + documents_xiyou
print("documents nums:", documents.__len__())


# 生成向量（embedding）
# model_id = "damo/nlp_corom_sentence-embedding_chinese-base"
model_id = "./corom-base"
embeddings = ModelScopeEmbeddings(model_id=model_id)
db = Chroma.from_documents(documents, embedding=embeddings)

# 检索
query = "美猴王是谁？"
docs = db.similarity_search(query, k=5)

# 打印结果
for doc in docs:
    print("===")
    print("metadata:", doc.metadata)
    print("page_content:", doc.page_content)


def detect_file_encoding(file_path):
    with open(file_path, 'rb') as f:
        result = chardet.detect(f.read())
    return result['encoding']

# file_path = '/Users/rude3knife/Desktop/三国演义.txt'
# encoding = detect_file_encoding(file_path)
# print(f'The encoding of file {file_path} is {encoding}')