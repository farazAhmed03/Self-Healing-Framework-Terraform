.PHONY: install test demo api dashboard lint clean

install:
	python -m pip install -r requirements.txt

test:
	python -m unittest discover -s tests -v

demo:
	python scripts/run_demo.py

api:
	uvicorn app.api:app --reload

dashboard:
	streamlit run dashboard.py

lint:
	ruff check app scripts tests dashboard.py

clean:
	rm -f data/audit.db
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
