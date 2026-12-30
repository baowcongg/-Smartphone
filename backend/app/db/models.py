"""SQLite schema. Prices are integer VND."""

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS products (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  brand        TEXT    NOT NULL,
  model        TEXT    NOT NULL,
  ram_gb       INTEGER NOT NULL,
  rom_gb       INTEGER NOT NULL,
  color        TEXT    NOT NULL,
  condition    TEXT    NOT NULL CHECK (condition IN ('new', 'used')),
  retail_price INTEGER NOT NULL CHECK (retail_price >= 0),
  stock        INTEGER NOT NULL CHECK (stock >= 0),
  image_url    TEXT    NOT NULL,
  -- 1 = listed in the homepage sections; 0 = only found through search and the chatbot.
  featured     INTEGER NOT NULL DEFAULT 0 CHECK (featured IN (0, 1)),
  -- Phone-only surfaces (models menu, chatbot) filter on this; rom_gb holds the SSD size for laptops.
  -- ram_gb/rom_gb are 0 for audio and accessories (not applicable). Allowed values are validated by the API schema,
  -- not a CHECK, because SQLite cannot widen a CHECK on an existing database.
  category     TEXT    NOT NULL DEFAULT 'phone'
);

CREATE INDEX IF NOT EXISTS idx_products_brand_model ON products (brand, model);

-- Quantity-based wholesale pricing was removed; drop the table from databases created before that.
DROP TABLE IF EXISTS price_tiers;

CREATE TABLE IF NOT EXISTS leads (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  name       TEXT    NOT NULL,
  phone      TEXT    NOT NULL,
  note       TEXT,
  created_at TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS users (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  email         TEXT    NOT NULL UNIQUE COLLATE NOCASE,
  name          TEXT    NOT NULL,
  password_hash TEXT    NOT NULL,
  created_at    TEXT    NOT NULL DEFAULT (datetime('now'))
);

-- Only the SHA-256 of the session token is stored, so a leaked database cannot be replayed as cookies.
-- expires_at is a unix timestamp (seconds).
CREATE TABLE IF NOT EXISTS sessions (
  token_hash TEXT    PRIMARY KEY,
  user_id    INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
  expires_at INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions (user_id);

-- Audit trail of account activity. user_id stays NULL for failed logins on unknown emails; `email` is what was typed.
CREATE TABLE IF NOT EXISTS login_events (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id    INTEGER REFERENCES users (id) ON DELETE SET NULL,
  email      TEXT    NOT NULL,
  kind       TEXT    NOT NULL CHECK (kind IN ('login', 'login_failed', 'register', 'logout')),
  ip         TEXT    NOT NULL DEFAULT '',
  user_agent TEXT    NOT NULL DEFAULT '',
  created_at TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_login_events_created ON login_events (id DESC);

CREATE TABLE IF NOT EXISTS orders (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  customer_name TEXT    NOT NULL,
  phone         TEXT    NOT NULL,
  address       TEXT    NOT NULL,
  note          TEXT,
  total         INTEGER NOT NULL CHECK (total >= 0),
  -- Voucher applied at checkout: `discount` is already subtracted from `total`.
  voucher_code  TEXT,
  discount      INTEGER NOT NULL DEFAULT 0 CHECK (discount >= 0),
  -- Set when the customer was signed in at checkout; NULL for guest orders. Powers "my orders".
  user_id       INTEGER REFERENCES users (id) ON DELETE SET NULL,
  created_at    TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS vouchers (
  code         TEXT    PRIMARY KEY COLLATE NOCASE,
  kind         TEXT    NOT NULL CHECK (kind IN ('percent', 'fixed')),
  -- percent: 1..100; fixed: VND off.
  value        INTEGER NOT NULL CHECK (value > 0),
  min_order    INTEGER NOT NULL DEFAULT 0 CHECK (min_order >= 0),
  -- Cap for percent vouchers; NULL = no cap.
  max_discount INTEGER CHECK (max_discount IS NULL OR max_discount > 0),
  -- NULL = never expires / unlimited uses.
  expires_at   TEXT,
  usage_limit  INTEGER CHECK (usage_limit IS NULL OR usage_limit > 0),
  used_count   INTEGER NOT NULL DEFAULT 0 CHECK (used_count >= 0),
  description  TEXT    NOT NULL DEFAULT ''
);

-- Line items are a snapshot (name and price at order time). product_id deliberately has no foreign key:
-- re-seeding the catalog deletes products and must never be blocked by, or rewrite, past orders.
CREATE TABLE IF NOT EXISTS order_items (
  order_id     INTEGER NOT NULL REFERENCES orders (id) ON DELETE CASCADE,
  product_id   INTEGER NOT NULL,
  product_name TEXT    NOT NULL,
  unit_price   INTEGER NOT NULL CHECK (unit_price >= 0),
  quantity     INTEGER NOT NULL CHECK (quantity >= 1),
  PRIMARY KEY (order_id, product_id)
);

CREATE TABLE IF NOT EXISTS newsletter_subscribers (
  email      TEXT    PRIMARY KEY COLLATE NOCASE,
  created_at TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS messages (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  session_id TEXT    NOT NULL,
  role       TEXT    NOT NULL CHECK (role IN ('user', 'assistant')),
  content    TEXT    NOT NULL,
  created_at TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_messages_session ON messages (session_id, id);
"""
