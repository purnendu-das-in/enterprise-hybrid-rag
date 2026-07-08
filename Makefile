.PHONY: install test lint api eval

install:
	python -m pip install -e ".[dev]"

test:
	pytest -q

lint:
	ruff check .

api:
	uvicorn apps.api.main:app --reload

eval:
	python -m apps.evaluation_runner.main --output evaluation/reports/latest.json
