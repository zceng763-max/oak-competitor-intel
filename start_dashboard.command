#!/bin/bash
# 双击这个文件启动 Dashboard

cd "$(dirname "$0")"
cd dashboard
echo "🌳 Oak Dashboard at http://localhost:3000"
npm run dev
