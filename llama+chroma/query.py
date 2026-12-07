"""交互式查询界面"""

from rag_engine import RAGEngine


def main():

    # 初始化（首次会下载模型，约100MB嵌入模型）
    engine = RAGEngine()
    # 显示统计
    print("📊 知识库状态:")

    for k, v in engine.get_stats().items():
        print(f" {k}: {v}")
        print("\n" + "="*50)

    # 交互循环

    print("💡 输入问题（输入 'quit' 退出，输入 'stats' 查看统计）\n")

    while True:
        try:
            question = input("❓ 你的问题: ").strip()
            if question.lower() == 'quit':
                print("👋 再见！")
                break
            elif question.lower() == 'stats':
                print(engine.get_stats())
                continue
            elif not question:
                continue

            # 执行查询
            result = engine.query(question)
            print(f"\n📝 回答:\n{result['answer']}\n")
            print("📚 参考来源:")
            for i, (src, chunk) in enumerate(zip(result['sources'], result['chunks']), 1):
                print(f" [{i}] {src}")
                print(f" 片段: {chunk}\n")
                print("-"*50)
        except KeyboardInterrupt:
            print("\n👋 再见！")
            break
        except Exception as e: \
            print(f"❌ 错误: {e}")


if __name__ == "__main__":
    main()