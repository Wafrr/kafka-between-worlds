# Kafka: Between Two Worlds
Backend: `cd backend && pip install -r requirements.txt && uvicorn main:app --reload` (Swagger: http://localhost:8000/docs)
Frontend: `cd frontend && npm install && npm run dev` (http://localhost:5173)
Tests: `cd backend && pytest`; `cd frontend && npm test`
PostgreSQL: set `DATABASE_URL=postgresql://user:password@localhost/kafka` and `JWT_SECRET` (SQLite is used by default).
# kafka-between-worlds
