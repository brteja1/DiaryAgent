PYTHON ?= python3
.DEFAULT_GOAL := test

.PHONY: submodules deps check-install test clean

submodules:
	git submodule update --init --recursive

deps:
	$(PYTHON) scripts/install.py

check-install:
	$(PYTHON) scripts/install.py --check

test:
	.venv/bin/python -m pytest -q

clean:
	find diary_agent_app tests scripts -type d -name __pycache__ -prune -exec rm -rf {} +
