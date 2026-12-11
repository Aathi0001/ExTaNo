import sqlite3

DB_PATH = "extano.db"  # Change this to your .db file path

def inspect_sqlite(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Get all user-created tables
    cursor.execute("SELECT name, sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
    tables = cursor.fetchall()

    if not tables:
        print("No tables found in database.")
        return

    for table_name, create_sql in tables:
        print("=" * 70)
        print(f"TABLE: {table_name.upper()}")
        print("=" * 70)

        # 1. Print Table Structure (Columns & Types)
        print("\n[STRUCTURE]")
        cursor.execute(f"PRAGMA table_info({table_name});")
        columns_info = cursor.fetchall()
        print(f"{'ID':<4} {'Column':<20} {'Type':<12} {'NotNull':<8} {'PK':<4}")
        print("-" * 52)
        col_names = []
        for col in columns_info:
            cid, name, col_type, notnull, dflt, pk = col
            col_names.append(name)
            print(f"{cid:<4} {name:<20} {col_type:<12} {notnull:<8} {pk:<4}")

        # 2. Print All Rows Neatly
        print("\n[DATA]")
        cursor.execute(f"SELECT * FROM {table_name};")
        rows = cursor.fetchall()

        if not rows:
            print("(No rows in this table)")
        else:
            # Calculate neat column widths
            widths = [len(str(name)) for name in col_names]
            for row in rows:
                for i, val in enumerate(row):
                    widths[i] = max(widths[i], len(str(val)))

            header = " | ".join(f"{name:<{widths[i]}}" for i, name in enumerate(col_names))
            print(header)
            print("-" * len(header))
            for row in rows:
                print(" | ".join(f"{str(val):<{widths[i]}}" for i, val in enumerate(row)))

        print("\n")

    conn.close()

if __name__ == "__main__":
    inspect_sqlite(DB_PATH)
