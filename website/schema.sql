-- npx wrangler d1 execute deutsch --remote --file schema.sql   (safe to re-run)
CREATE TABLE IF NOT EXISTS visitors (
  id TEXT PRIMARY KEY,            -- random id made in the visitor's browser
  name TEXT NOT NULL,
  country TEXT,
  first_seen TEXT NOT NULL,
  last_seen TEXT NOT NULL,
  visits INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  visitor TEXT, name TEXT,
  type TEXT NOT NULL,             -- 'visit' (portal opened) | 'test' (Hören test submitted)
  vid TEXT, score INTEGER, max INTEGER,
  country TEXT, at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS downloads (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  deck TEXT NOT NULL, visitor TEXT, name TEXT, country TEXT, at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS events_visitor ON events(visitor);
CREATE INDEX IF NOT EXISTS downloads_deck ON downloads(deck);
