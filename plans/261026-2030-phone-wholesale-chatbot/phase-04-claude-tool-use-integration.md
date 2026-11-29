---
phase: 4
title: "Claude tool-use integration (Python)"
status: pending
priority: P1
effort: "4h"
dependencies: [2]
---

# Phase 4: Claude tool-use integration

## Overview
Thay mock bằng Claude: LLM hiểu câu hỏi tiếng Việt, gọi tool, diễn đạt kết quả.

## Requirements
- Functional: tools `search_products`, `get_product_detail`, `quote_price` (+ `save_lead` ở phase 5); vòng lặp tool tối đa 4; stream text về UI; gửi `products` event từ tool result.
- Non-functional: system prompt: chỉ dùng dữ liệu tool, không bịa giá/tồn kho, hết hàng → gợi ý mẫu gần nhất, ngoài phạm vi → nhắc liên hệ nhân viên, hiểu viết tắt ("tr", "ip15"); `max_tokens` cap; key chỉ ở server; input ≤ 500 ký tự; lịch sử ≤ 10 lượt.

## Architecture
`POST /api/chat` → `run_chat_turn()` (async generator): `client.messages.stream(...)` với tools → nếu `stop_reason == "tool_use"` thì chạy tool local (pydantic từ phase 2) → gửi `tool_result` → lặp. Tool result là JSON từ DB. Lỗi tool trả `is_error` để model tự xử lý. `StreamingResponse(media_type="text/event-stream")`. Anthropic client inject được để test bằng stub.

## Related Code Files
- Create: `backend/app/chat/{run_chat_turn,tool_definitions,tool_executor,system_prompt,rate_limiter}.py`, `backend/tests/test_chat_*.py`
- Modify: `backend/app/routes_chat.py`, `backend/.env.example` (`ANTHROPIC_API_KEY`)

## Implementation Steps
1. Tool definitions sinh từ pydantic `model_json_schema()`.
2. Executor map tên tool → hàm phase 2.
3. Vòng lặp stream → SSE.
4. Rate limiter in-memory theo IP.
5. Test với Anthropic client stub + 1 lần chạy thật bằng tay.

## Success Criteria
- [ ] "iPhone 15 128GB dưới 18 triệu lấy 20 máy" → thẻ SP + giá sỉ đúng DB
- [ ] "có Nokia không" → trả lời không có, không bịa
- [ ] Vượt rate limit → 429 và UI thông báo

## Risk Assessment
Prompt injection: tool chỉ đọc DB + `save_lead` có validate; không có tool ghi/xóa nguy hiểm. Model nói sai giá → thẻ SP (nguồn DB) vẫn đúng; prompt buộc trích số từ tool.
