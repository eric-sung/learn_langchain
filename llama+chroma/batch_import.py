"""批量导入文件夹中的文档"""

import os
from rag_engine import RAGEngine


def main():
    engine = RAGEngine()

    folder = input("请输入要导入的文件夹路径: ").strip()

    if not os.path.exists(folder):
        print("❌ 路径不存在")
        return

    files = [f for f in os.listdir(folder) if f.endswith(('.pdf', '.docx', '.doc', '.txt', '.md'))]
    print(f"找到 {len(files)} 个文档")

    for f in files:
        full_path = os.path.join(folder, f)
        try:
            engine.add_document(full_path)
        except Exception as e:
            print(f"❌ 导入失败 {f}: {e}")

    print(f"\n✅ 导入完成，当前共 {engine.get_stats()['文档片段数']} 个片段")


if __name__ == "__main__":
    main()
