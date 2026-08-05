PORT=57137
.PHONY: install run test seed
install:
	python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
run:
	chmod +x ./start.sh && PORT=57137 bash ./start.sh
test:
	pytest tests/ -v --tb=short
seed:
	python3 seed.py
