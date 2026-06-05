#!/bin/bash
# 双击这个文件跑 Pipeline

cd "$(dirname "$0")"
cd competitor-monitoring
echo "🌳 Running pipeline..."
python3 pipeline.py --dry-run
echo ""
echo "✅ Done! (dry run, 正式跑去掉 --dry-run)"
read -p "按 Enter 退出"
