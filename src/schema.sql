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

CREATE TABLE reference_tags (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  reference_id INTEGER NOT NULL,
  tag TEXT NOT NULL,
  FOREIGN KEY (reference_id) REFERENCES book_references(id)
);
