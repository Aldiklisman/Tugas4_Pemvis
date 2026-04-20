import sqlite3
from typing import List, Tuple, Optional


class Database:
    def __init__(self, path: str = "buku.db"):
        self.path = path
        self.conn = sqlite3.connect(self.path)
        self._create_table()

    def _create_table(self):
        sql = """
        CREATE TABLE IF NOT EXISTS buku (
            kode TEXT PRIMARY KEY,
            judul TEXT NOT NULL,
            pengarang TEXT NOT NULL,
            tahun INTEGER NOT NULL,
            stok INTEGER NOT NULL,
            kategori TEXT NOT NULL
        )
        """
        self.conn.execute(sql)
        self.conn.commit()

    def insert(self, data: Tuple[str, str, str, int, int, str]) -> None:
        sql = "INSERT INTO buku (kode, judul, pengarang, tahun, stok, kategori) VALUES (?, ?, ?, ?, ?, ?)"
        self.conn.execute(sql, data)
        self.conn.commit()

    def update(self, kode: str, data: Tuple[str, str, int, int, str]) -> None:
        sql = "UPDATE buku SET judul = ?, pengarang = ?, tahun = ?, stok = ?, kategori = ? WHERE kode = ?"
        self.conn.execute(sql, (*data, kode))
        self.conn.commit()

    def delete(self, kode: str) -> None:
        sql = "DELETE FROM buku WHERE kode = ?"
        self.conn.execute(sql, (kode,))
        self.conn.commit()

    def get_all(self) -> List[Tuple[str, str, str, int, int, str]]:
        cur = self.conn.execute("SELECT kode, judul, pengarang, tahun, stok, kategori FROM buku ORDER BY judul")
        return cur.fetchall()

    def get(self, kode: str) -> Optional[Tuple[str, str, str, int, int, str]]:
        cur = self.conn.execute("SELECT kode, judul, pengarang, tahun, stok, kategori FROM buku WHERE kode = ?", (kode,))
        row = cur.fetchone()
        return row

    def exists(self, kode: str) -> bool:
        cur = self.conn.execute("SELECT 1 FROM buku WHERE kode = ?", (kode,))
        return cur.fetchone() is not None

    def close(self):
        self.conn.close()
