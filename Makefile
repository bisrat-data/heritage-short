PY=python3

film:
	$(PY) -m pipeline.run_all

radio:
	$(PY) -m pipeline.run_all --radio-only

mock:
	$(PY) -m pipeline.run_all --mock

validate:
	$(PY) -m pipeline.validate

smoke:
	$(PY) -m pipeline.smoke_test

costs:
	$(PY) -m pipeline.costs_report

.PHONY: film radio mock validate smoke costs
