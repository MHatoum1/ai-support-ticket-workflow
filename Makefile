.PHONY: test test-e2e test-routing test-observability api

test:
	PYTHONPATH=code/src python -m pytest code/tests -q

test-e2e:
	PYTHONPATH=code/src python -m pytest code/tests/test_end_to_end_workflow.py -q

test-routing:
	PYTHONPATH=code/src python -m pytest code/tests/test_routing_service.py -q

test-observability:
	PYTHONPATH=code/src python -m pytest code/tests/test_observability_service.py -q

api:
	PYTHONPATH=code/src uvicorn api.app:app --reload
