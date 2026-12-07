"""重建索引（文档更新后使用）"""


import shutil
from config import CHROMA_PATH
from rag_engine import RAGEngine


def main():
    print("⚠️ 警告: 这将删除现有索引并重建")
    confirm = input("确认删除并重建? (yes/no): ")

    if confirm.lower() != 'yes':
        print("已取消")
        return

    # 删除旧数据库
    if os.path.exists(CHROMA_PATH):
        shutil.rmtree(CHROMA_PATH)

    print(f"🗑️ 已删除: {CHROMA_PATH}")

    # 重新初始化（自动重建）
    engine = RAGEngine()
    print("✅ 重建完成")


if __name__ == "__main__":
    import os
    main()