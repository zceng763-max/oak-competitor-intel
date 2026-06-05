#!/bin/bash
# ==============================================
# Oak Competitor Intelligence — 一键启动器
# ==============================================

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}🌳 Oak Competitor Intelligence${NC}"
echo -e "${BLUE}================================${NC}"
echo ""
echo "1) 🚀  跑 Pipeline（监控竞品）"
echo "2) 📊  开 Dashboard（网页看板）"
echo "3) 🔄  开 n8n（定时调度）"
echo "4) 📦  导出数据到 Dashboard"
echo "5) 🚀  全流程（Pipeline + 导出 + Dashboard）"
echo "q) ❌  退出"
echo ""

read -p "选一个 [1-5/q]: " choice

case $choice in
  1)
    echo -e "\n${GREEN}▶️  Running pipeline (dry run)...${NC}\n"
    cd competitor-monitoring && python3 pipeline.py --dry-run
    echo -e "\n${GREEN}✅ Done! 正式跑去掉 --dry-run${NC}"
    ;;
  2)
    echo -e "\n${GREEN}▶️  Starting Dashboard at http://localhost:3000${NC}\n"
    cd dashboard && npm run dev
    ;;
  3)
    echo -e "\n${GREEN}▶️  Starting n8n at http://localhost:5678${NC}\n"
    n8n start
    ;;
  4)
    echo -e "\n${GREEN}▶️  Exporting data to Dashboard...${NC}\n"
    cd competitor-monitoring && python3 data_export.py
    echo -e "\n${GREEN}✅ Data exported! Refresh Dashboard.${NC}"
    ;;
  5)
    echo -e "\n${GREEN}▶️  Full pipeline + dashboard...${NC}\n"
    cd competitor-monitoring && python3 pipeline.py --dry-run
    python3 data_export.py
    echo -e "\n${GREEN}✅ Pipeline done, data exported!${NC}"
    echo -e "   然后开 Dashboard: 选 2 或者双击 start_dashboard.command"
    ;;
  q|Q)
    echo "Bye."
    exit 0
    ;;
  *)
    echo -e "\n${YELLOW}⚠️  输入 1-5 或 q${NC}"
    ;;
esac

echo ""
read -p "按 Enter 退出..."
