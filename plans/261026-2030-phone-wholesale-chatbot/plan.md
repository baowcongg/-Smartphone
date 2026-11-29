---
title: "Phone wholesale search chatbot"
status: in-progress
mode: auto (moderate, research skipped: stack pre-decided)
created: 2026-10-26
blockedBy: []
blocks: []
---

# Phone Wholesale Search Chatbot

Web chatbot tiếng Việt: khách hỏi tự nhiên → LLM gọi tool tìm sản phẩm trong DB → UI hiện thẻ sản phẩm + giá sỉ theo số lượng. Lưu lead (tên + SĐT).

## Stack (user yêu cầu: Python + JS)
- **Backend:** Python 3.13, FastAPI, stdlib `sqlite3`, pydantic v2, `anthropic` SDK, pytest.
- **Frontend:** React + Vite + TypeScript + Tailwind (SPA). Chọn bởi user.
- Cấu trúc: `backend/` và `frontend/` trong cùng repo.

## Architecture Decisions (chốt trước khi code)

| # | Decision | Lý do |
|---|----------|-------|
| A1 | FastAPI (backend) + React/Vite SPA (frontend). Dev: Vite proxy `/api` → `:8100` (8000 bị chiếm trên máy dev). Prod: FastAPI phục vụ `frontend/dist` → deploy 1 service | Đúng yêu cầu stack, 1 deploy |
| A2 | SQLite qua `sqlite3` stdlib, SQL thuần, không ORM | YAGNI; dễ đổi Postgres sau |
| A3 | LLM chỉ **diễn đạt + trích tham số**; giá/tồn kho đọc từ DB qua tool | Chống bịa giá |
| A4 | Giá sỉ tính **server-side** (`price_tier_calculator.py`), LLM không tự nhân | Chính xác, test được |
| A5 | Thẻ SP render từ dữ liệu có cấu trúc (SSE event `products`), không parse text LLM | Giá trên thẻ luôn đúng |
| A6 | Tool loop thủ công với `anthropic` SDK (model `claude-sonnet-5-5`), stream SSE qua `POST /api/chat` (client dùng fetch + ReadableStream) | Kiểm soát, ít phụ thuộc |
| A7 | Tools: `search_products`, `get_product_detail`, `quote_price`, `save_lead` | Đủ cho MVP |
| A8 | API key chỉ ở server (`backend/.env`); giới hạn input + rate limit theo IP | Bảo mật/chi phí |
| A9 | Không auth khách, không giỏ hàng, không thanh toán. `/leads` bảo vệ HTTP Basic (`LEADS_ADMIN_PASSWORD`) | YAGNI |

## Data Model (tóm tắt)
`products(id, brand, model, ram_gb, rom_gb, color, condition, retail_price, stock, image_url)`
`price_tiers(product_id, min_qty, unit_price)` · `leads(id, name, phone, note, created_at)` · `messages(id, session_id, role, content, created_at)`

## Phases

| # | Phase | Priority | Status |
|---|-------|----------|--------|
| 01 | [Scaffold + schema + seed](phase-01-scaffold-schema-seed.md) | P1 | completed (Python) |
| 02 | [Search + price-tier core](phase-02-search-and-price-core.md) | P1 | completed (Python) |
| 03 | [Chat UI + product cards](phase-03-chat-ui-product-cards.md) | P1 | pending |
| 04 | [Claude tool-use integration](phase-04-claude-tool-use-integration.md) | P1 | pending |
| 05 | [Leads + chat history](phase-05-leads-and-history.md) | P2 | pending |
| 06 | [Testing, review, deploy](phase-06-testing-review-deploy.md) | P1 | pending |

Dependencies: 01 → 02 → (03 ∥ 04) → 05 → 06. Phase 03 chạy được với mock trước 04.

## Validation Log

### Session 1 (2026-10-26)
| Câu hỏi | Quyết định (user xác nhận) |
|---------|----------------------------|
| Deploy | Railway/Fly/VPS + SQLite (volume). Không dùng Vercel |
| Dữ liệu | Seed mẫu trước; import CSV/Excel sau MVP |
| Nhận lead | Lưu DB + trang `/leads` đơn giản, mật khẩu env |
| Giá sỉ | Công khai theo bậc, không gating SĐT |

### Session 2 — Stack change (2026-10-26)
User: "stack yêu cầu: python + js (react, vue...)". Xác nhận: **React + Vite + TS**, **FastAPI**, **port Phase 1-2 sang Python**, xóa code Next.js.
Đảo ngược quyết định A1/A2/A6 cũ (Next.js + TS). Schema, dữ liệu mẫu, bậc giá, các quyết định ở Session 1 giữ nguyên.
Code Next.js/TS đã viết (phase 1-2, 21 test TS) bị thay thế; logic/test được port 1-1 sang Python.

## Review Notes
- Rủi ro: tiếng Việt không dấu / viết tắt ("ip15", "tr" = triệu) → system prompt + test.
- Rủi ro: chi phí API → rate limit + cap `max_tokens` + tối đa 4 vòng tool.
- Rủi ro: SSE qua proxy bị buffer → header `Cache-Control: no-cache`, `X-Accel-Buffering: no`.

## Unresolved Questions
1. Giá đã gồm VAT chưa? (chỉ ảnh hưởng nhãn hiển thị)
