CREATE TABLE book_references (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  author TEXT NOT NULL,
  year INTEGER NOT NULL
);

CREATE TABLE reference_tags (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  reference_id INTEGER NOT NULL,
  tag TEXT NOT NULL,
  FOREIGN KEY (reference_id) REFERENCES book_references(id)
);