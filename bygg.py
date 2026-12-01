"""Bygg SQLite og en lokal nettvisning fra de kildebelagte prisradene."""
import json
import sqlite3
from shutil import copytree
from pathlib import Path

root = Path(__file__).resolve().parent
rows = json.loads((root / "priser.json").read_text(encoding="utf-8-sig"))
columns = ("buyer", "area", "list", "date", "url", "basis", "diameter",
           "species", "quality", "price", "unit", "type", "checked", "page",
           "length_cm", "note")
values = [tuple(row.get(column) for column in columns) for row in rows]

with sqlite3.connect(root / "priser.sqlite") as db:
    db.execute("BEGIN")
    db.execute("""CREATE TABLE IF NOT EXISTS prices (
        buyer TEXT NOT NULL, area TEXT NOT NULL, list TEXT NOT NULL,
        date TEXT NOT NULL, url TEXT, basis TEXT NOT NULL, diameter TEXT NOT NULL,
        species TEXT NOT NULL, quality TEXT NOT NULL, price REAL NOT NULL CHECK(price >= 0),
        unit TEXT NOT NULL, type TEXT NOT NULL, checked TEXT NOT NULL,
        page INTEGER NOT NULL, length_cm INTEGER, note TEXT,
        UNIQUE(buyer, area, list, date, basis, diameter, species, quality, unit, type)
    )""")
    db.execute("DELETE FROM prices")
    db.executemany(f"INSERT INTO prices VALUES ({','.join('?' for column in columns)})", values)
    assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
    assert db.execute("SELECT COUNT(*) FROM prices").fetchone() == (len(rows),)

template = (root / "visning.html").read_text(encoding="utf-8-sig")
embedded = json.dumps(rows, ensure_ascii=False).replace("<", "\\u003c")
html = template.replace("__PRICE_DATA__", embedded)
(root / "index.html").write_text(html, encoding="utf-8")
if (root / ".openai" / "hosting.json").is_file():
    dist = root / "dist"
    dist.mkdir(exist_ok=True)
    (dist / "index.html").write_text(html, encoding="utf-8")
    copytree(root / "originaler", dist / "originaler", dirs_exist_ok=True)
print(f"{len(rows)} prisrader skrevet til SQLite og nettvisning.")


