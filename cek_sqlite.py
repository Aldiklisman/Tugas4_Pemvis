import sqlite3

print(f"sqlite3 version (binding): {getattr(sqlite3, '__version__', 'n/a')}")
print (f"sqlite3 version (library): {sqlite3.sqlite_version}")

try:
    import pyside6
    print(f"PySide6 version: {pyside6.__version__}")
except ImportError:
    print("PySide6 not found")

print ("selesai")