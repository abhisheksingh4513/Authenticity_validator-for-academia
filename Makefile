# Development helpers for Auth-Validator project

# Start the backend API server
start-api:
	python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Start the frontend development server
start-frontend:
	cd frontend && npm install && npm run dev

# Start both frontend and backend (run in separate terminals)
dev:
	@echo "Run these commands in separate terminals:"
	@echo "1. make start-api"
	@echo "2. make start-frontend"

# Install Python dependencies
install:
	pip install -r requirements.txt

# Install frontend dependencies
install-frontend:
	cd frontend && npm install

# Run field validation demo
test-validation:
	python test_field_validation_demo.py

# Clean up Python cache files
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete 2>/dev/null || true

.PHONY: start-api start-frontend dev install install-frontend test-validation clean
