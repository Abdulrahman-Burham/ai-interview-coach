# Contribution Guide

Thank you for contributing to **AI Interview Coach**!

## Development Workflow

1. Create a feature branch from `main`:
   ```bash
   git checkout -b feat/your-feature-name
   ```
2. Follow modular architecture boundaries:
   - Keep AI inference logic inside `backend/app/ai/<module>/`.
   - Keep database access inside `backend/app/repositories/`.
   - Keep business orchestration inside `backend/app/services/`.
3. Never commit `.env`, API keys, private CVs, database files (`*.db`), or raw media recordings.
4. Add unit/integration tests for every new endpoint or AI module:
   ```bash
   cd backend && pytest -v
   cd frontend && npm run build && npm test
   ```
5. Re-run academic evaluation benchmarks if modifying NLP/CV scoring logic:
   ```bash
   python scripts/run_experiments.py
   ```
6. Submit a Pull Request targeting `main` and ensure GitHub Actions CI passes.
