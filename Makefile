.PHONY: help install install-dev test clean build publish

help:  ## 显示帮助信息
	@echo "可用的命令:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install:  ## 安装项目
	pip install -e .

install-dev:  ## 安装开发依赖
	pip install -e ".[dev]"

test:  ## 运行测试
	python -m pytest tests/ -v

test-basic:  ## 运行基本功能测试
	python tests/test_migrator.py

clean:  ## 清理构建文件
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf __pycache__/
	rm -rf .pytest_cache/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

build: clean  ## 构建项目
	python setup.py sdist bdist_wheel

publish: build  ## 发布到PyPI
	twine upload dist/*

run:  ## 运行程序（图形界面）
	python scripts/run.py

run-cli:  ## 运行程序（命令行界面）
	python scripts/run.py --cli

run-list:  ## 列出可迁移软件
	python scripts/run.py --list

run-migrated:  ## 列出已迁移软件
	python scripts/run.py --migrated

run-cleanup:  ## 清理备份目录
	python scripts/run.py --cleanup

format:  ## 格式化代码
	black src/ tests/

lint:  ## 代码检查
	flake8 src/ tests/
	mypy src/

check: format lint test  ## 运行所有检查
