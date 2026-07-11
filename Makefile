PYTHON ?= python3

.PHONY: install seed run test eval replay preflight preflight-cloud

install:
	$(PYTHON) -m pip install -e '.[dev]'

seed:
	$(PYTHON) -m app.seed

run:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

test:
	pytest

eval:
	$(PYTHON) scripts/build_evaluation_set.py --output data/processed/evaluation_1000.jsonl

replay:
	$(PYTHON) scripts/run_replay.py --dataset data/processed/evaluation_1000.jsonl

preflight:
	$(PYTHON) scripts/preflight.py --profile local

preflight-cloud:
	$(PYTHON) scripts/preflight.py --profile cloud
