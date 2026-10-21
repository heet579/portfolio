.PHONY: install test dry-run up down migrate api dashboard
install:
	python -m pip install -r requirements.txt
test:
	python -m pytest -q
dry-run:
	python scripts/ingest.py --limit 10 --dry-run
up:
	docker compose up -d --build
down:
	docker compose down
migrate:
	alembic upgrade head
api:
	uvicorn src.api.main:app --reload
dashboard:
	streamlit run streamlit_app.py

