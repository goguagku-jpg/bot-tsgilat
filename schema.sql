CREATE TABLE users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  telegram_id TEXT,
  first_name TEXT,
  last_name TEXT,
  dob TEXT,
  nationality TEXT,
  passport_no TEXT,
  passport_expiry TEXT,
  phone TEXT,
  destination_country TEXT,
  application_reference TEXT,
  status TEXT DEFAULT 'pending',
  status_msg TEXT,
  created_at TEXT DEFAULT (datetime('now')),
  updated_at TEXT DEFAULT (datetime('now'))
);
