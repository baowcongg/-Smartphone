"""Greetings in the catalog-only answer: a bare "xin chào" is answered by asking how we can help, in varied wording."""
import random

from app.repositories.product_repository import normalize_text

# Words that make a greeting; with accents removed, as normalize_text produces them.
_GREETING_WORDS = frozenset({"chao", "hello", "helo", "hallo", "halo", "hi", "hey", "alo", "yo"})
_FILLER_WORDS = frozenset(
    {"xin", "shop", "ban", "oi", "ad", "admin", "anh", "chi", "em", "a", "nhe", "nha", "ca", "nha", "nhan", "vien", "tu", "van", "cua", "hang", "co", "ai", "khong"}
)
MAX_GREETING_WORDS = 6  # longer messages carry a real question after the greeting

REPLIES = (
    "Xin chào bạn! Mình có thể giúp gì cho bạn ạ? Bạn đang tìm điện thoại hãng nào, tầm giá bao nhiêu?",
    "Chào bạn! Rất vui được hỗ trợ. Bạn cần mình tư vấn điện thoại, xem giá hay kiểm tra máy còn hàng ạ?",
    "Dạ xin chào! Bạn cần tìm máy nào, hay muốn mình gợi ý theo tầm giá ạ?",
    "Chào bạn, mình là nhân viên tư vấn. Bạn muốn xem giá, so sánh các dòng máy hay tìm máy theo ngân sách ạ?",
    "Hello bạn! Hôm nay bạn cần mình hỗ trợ gì ạ? Cứ nói hãng hoặc tầm giá bạn quan tâm nhé.",
)


def is_greeting(message: str) -> bool:
    words = normalize_text(message).replace(",", " ").replace("!", " ").replace("?", " ").replace(".", " ").split()
    if not words or len(words) > MAX_GREETING_WORDS:
        return False
    return any(w in _GREETING_WORDS for w in words) and all(w in _GREETING_WORDS | _FILLER_WORDS for w in words)


def greeting_reply() -> str:
    return random.choice(REPLIES)
