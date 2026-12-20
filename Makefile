.PHONY: test validate check

test:
	python3 -I tests/guard/test_guard.py
	python3 -I tests/state/test_state.py

validate:
	claude plugin validate --strict plugins/keram
	claude plugin validate --strict .

check: test validate
