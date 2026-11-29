---
phase: 2
title: "Search + price-tier core (Python)"
status: completed
priority: P1
effort: "3h"
dependencies: [1]
---

# Phase 2: Search + price-tier core

## Overview
Logic nghiệp vụ thuần (không AI): tìm kiếm có lọc, chi tiết sản phẩm, tính giá sỉ. Port 1-1 từ bản TS đã verify (21 test).

## Requirements
- Functional: `search_products(db, SearchInput)` (brand, model, min/max_price, ram_gb, rom_gb, condition, in_stock_only, limit); `get_product_detail`; `quote_for_quantity` chọn bậc `min_qty ≤ qty` cao nhất, kiểm tồn kho, trả `None` nếu qty không hợp lệ/SP không tồn tại.
- Non-functional: validate bằng pydantic; SQL tham số hóa; limit mặc định 5, tối đa 10; brand/model khớp theo **từ nguyên vẹn** sau khi bỏ dấu ("15" ≠ "150"); sắp xếp: khớp model chính xác trước, rồi giá lẻ tăng dần.

## Architecture
`backend/app/products/`: `models.py` (pydantic), `search.py`, `price_tier_calculator.py`. Hàm nhận `conn` (sqlite3) để test dùng DB in-memory. `GET /api/products` để debug. Pydantic model dùng lại cho tool schema Claude (DRY).

## Related Code Files
- Create: `backend/app/products/{__init__,models,search,price_tier_calculator}.py`, `backend/app/routes_products.py`, `backend/app/main.py`, `backend/tests/{conftest,test_search,test_price_tier_calculator}.py`

## Implementation Steps
1. Models + validation.
2. Search: filter số/enum trong SQL, brand/model trong Python (bỏ dấu bằng `unicodedata`).
3. Quote calculator.
4. Route debug + `/api/health`.
5. Tests: port 21 case TS (lọc giá/RAM/ROM/condition, tồn kho, biên bậc giá 1/9/10/11/49/50, qty>stock, SP không tồn tại, chuỗi SQL injection, limit>max → 422).

## Success Criteria
- [x] pytest pass, đủ các case trên
- [x] API thật trên DB seed trả đúng bậc giá (Samsung ≤10tr, RAM 8GB → A35, A55)

## Risk Assessment
Khớp tên mờ ("ip15 pm") → để LLM chuẩn hóa qua system prompt; fuzzy nâng cao để sau (YAGNI).

## Implementation Notes
- Ported 1-1 from the verified TS version; same results on the seeded DB (iPhone 15 tiers 19.39M / 18.79M / 18.19M).
- Bug found by the API test: FastAPI runs a sync dependency and its endpoint on different threadpool threads, so a connection opened in `get_conn` failed with `ProgrammingError` in the endpoint. Fixed with `check_same_thread=False` (one connection per request, used sequentially).
- API query params are snake_case (`min_price`, `ram_gb`, `in_stock_only`).
- Verified: 28 pytest pass (tier boundaries 1/9/10/11/49/50, stock, SQL-injection string, limit cap, API 200/422); live uvicorn API returns correct tiers across repeated requests.
