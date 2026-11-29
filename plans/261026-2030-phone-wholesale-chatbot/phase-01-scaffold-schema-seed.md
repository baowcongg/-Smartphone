---
phase: 1
title: "Scaffold + schema + seed (Python)"
status: completed
priority: P1
effort: "2h"
dependencies: []
---

# Phase 1: Scaffold + schema + seed

## Overview
Dọn code Next.js cũ; tạo `backend/` (FastAPI) + `frontend/` (Vite React TS). Schema SQLite, seed 30 điện thoại mẫu với bậc giá sỉ.

## Requirements
- Functional: DB tự tạo; seed idempotent (`python -m app.seed`).
- Non-functional: file ≤200 dòng, snake_case Python / kebab-case JS; `.env` không commit; có `.env.example`.

## Architecture
`backend/app/db.py` (kết nối + schema SQL), `backend/app/seed_data.py` (danh sách 30 SP + `build_price_tiers`), `backend/app/seed.py` (runner). Giá là số nguyên VND. Tiers: 1+ −3%, 10+ −6%, 50+ −9% so với giá lẻ, làm tròn 10k.

## Related Code Files
- Delete: toàn bộ Next.js ở root (`src/`, `public/`, `next.config.ts`, `package*.json`, `tsconfig.json`, `eslint.config.mjs`, `vitest.config.mts`, `scripts/`, `AGENTS.md`, `next-env.d.ts`, `node_modules/`, `.next/`)
- Create: `backend/requirements.txt`, `backend/app/{__init__,db,seed_data,seed}.py`, `backend/.env.example`, `frontend/` (create vite react-ts), `README.md`
- Modify: `.gitignore` (Python + node + `backend/data/`)

## Implementation Steps
1. Xóa file Next.js; giữ `plans/`, `.git`.
2. `python -m venv backend/.venv`; cài `fastapi uvicorn[standard] pydantic anthropic python-dotenv pytest httpx`; ghi `requirements.txt`.
3. Viết db/schema, seed_data (cùng 30 SP đã dùng), seed runner.
4. `npm create vite@latest frontend -- --template react-ts`; cài Tailwind v4.
5. `.gitignore`, README chạy dev.

## Success Criteria
- [x] `python -m app.seed` chạy 2 lần: 30 sản phẩm, 90 bậc giá
- [x] `uvicorn app.main:app --port 8100` lên được (health endpoint)
- [x] `npm run dev` + `npm run build` trong `frontend/` pass

## Risk Assessment
Port số/tên sai so với bản TS → so sánh số lượng và giá iPhone 15 (19.39M / 18.79M / 18.19M).

## Implementation Notes
- Next.js code (TS) removed per user decision; Python port verified identical: 30 products / 90 tiers, iPhone 15 tiers 19.39M / 18.79M / 18.19M.
- Backend dev port is **8100** (8000 occupied on the dev machine); Vite proxies `/api` there.
- Vite dev server listens on IPv6 `localhost`; test with `localhost`, not `127.0.0.1`.
- Verified: seed twice idempotent; `vite build` clean; `/api/health` OK through the Vite proxy.
