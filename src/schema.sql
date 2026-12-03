CREATE TABLE book_references (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  author TEXT NOT NULL,
  year INTEGER NOT NULL
);

CREATE TABLE article_references (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  author TEXT NOT NULL,
  journal TEXT NOT NULL,
  year INTEGER NOT NULL,
  volume INTEGER NOT NULL,
  pages TEXT NOT NULL
);

CREATE TABLE inproceeding_references (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  author TEXT NOT NULL,
  year INTEGER NOT NULL,
  booktitle TEXT NOT NULL,
  pages TEXT
);

CREATE TABLE IF NOT EXISTS tags (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS reference_tags (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  book_reference_id INTEGER,
  article_reference_id INTEGER,
  inproceeding_reference_id INTEGER,
  tag_id INTEGER NOT NULL,
  CHECK (
    (book_reference_id IS NOT NULL) +
    (article_reference_id IS NOT NULL) +
    (inproceeding_reference_id IS NOT NULL) = 1
  ),
  FOREIGN KEY (book_reference_id) REFERENCES book_references(id) ON DELETE CASCADE,
  FOREIGN KEY (article_reference_id) REFERENCES article_references(id) ON DELETE CASCADE,
  FOREIGN KEY (inproceeding_reference_id) REFERENCES inproceeding_references(id) ON DELETE CASCADE,
  FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE,
  UNIQUE (book_reference_id, tag_id),
  UNIQUE (article_reference_id, tag_id),
  UNIQUE (inproceeding_reference_id, tag_id)
);
