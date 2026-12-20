.PHONY: test lint validate check

test:
	python3 -I tests/guard/test_guard.py
	python3 -I tests/state/test_state.py
	python3 -I tests/help/test_help.py

lint:
	python3 -I tools/lint-plugin.py

validate:
	claude plugin validate --strict plugins/keram
	claude plugin validate --strict .

check: test lint validate
