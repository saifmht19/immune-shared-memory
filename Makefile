.PHONY: install test quick experiments tables llm-mock clean-cache

install:            ## install the package and test tools (inside a virtual env)
	pip install -e ".[dev]"

test:               ## run all unit and integration tests (about 1 minute)
	pytest

quick:              ## 30-second sanity comparison of every defence
	immunemem quick

experiments:        ## run E01-E10 with the seeds in each YAML (about 3 minutes)
	immunemem run-all --out results

tables:             ## print Markdown tables from results/
	python scripts/make_tables.py

llm-mock:           ## Testbed B with the free mock model
	immunemem llm --backend mock --defense dca

clean-cache:        ## delete cached LLM answers (forces new API calls!)
	rm -rf .llm_cache
