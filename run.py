"""
快捷入口文件 - 一键运行Demo
"""
import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from demo import main

if __name__ == "__main__":
    main()
