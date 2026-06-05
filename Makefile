# Oak Competitor Intelligence — Makefile
# 用命令行跑: make <target>
# 也可以看 README

.PHONY: help pipeline dashboard n8n export full dev

help:
	@echo "🌳 Oak — Makefile 命令"
	@echo "========================"
	@echo "make pipeline    — 跑 Pipeline (dry run)"
	@echo "make run        — 跑 Pipeline (正式, 带告警)"
	@echo "make dashboard  — 开 Dashboard (localhost:3000)"
	@echo "make n8n        — 开 n8n (localhost:5678)"
	@echo "make export     — 导出数据到 Dashboard"
	@echo "make full       — Pipeline + 导出 + Dashboard"
	@echo "make dev        — 开发模式 (Dashboard hot reload)"
	@echo ""

pipeline:
	cd competitor-monitoring && python3 pipeline.py --dry-run

run:
	cd competitor-monitoring && python3 pipeline.py

dashboard:
	cd dashboard && npm run dev

n8n:
	n8n start

export:
	cd competitor-monitoring && python3 data_export.py

full: pipeline export dashboard

dev:
	cd dashboard && npm run dev

build:
	cd dashboard && npm run build
