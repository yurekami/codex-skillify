.PHONY: install test test-unit test-integration eval doctor doctor-fix smoke clean

install:
	pip install -e ".[dev]"

test:
	pytest

test-unit:
	pytest -m "not integration and not e2e"

test-integration:
	pytest -m integration

smoke:
	pytest -m e2e

eval:
	skillify eval

doctor:
	skillify doctor

doctor-fix:
	skillify doctor --fix

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
