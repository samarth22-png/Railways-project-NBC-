"""
Database Checker Utility.
Run: python check_db.py
"""

import pyodbc

connection_string = (
    "Driver={ODBC Driver 17 for SQL Server};"
    "Server=localhost\\SQLEXPRESS;"
    "Database=BearingDB;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)

try:
    print("Connecting to SQL Server Express...")
    with pyodbc.connect(connection_string) as conn:
        with conn.cursor() as cursor:
            # 1. Get Total Count
            cursor.execute("SELECT COUNT(*) FROM BearingInspections")
            total_rows = cursor.fetchone()[0]
            print(f"\n[SUCCESS] Connected to database 'BearingDB'.")
            print(f"Total records in 'BearingInspections' table: {total_rows}")
            
            # 2. Get Recent Records
            print("\nShowing the 10 most recent entries in SQL database:")
            print("=" * 100)
            print(f"{'ID':<5} | {'Date':<12} | {'Shift':<5} | {'Part':<8} | {'Operation':<12} | {'TR':<8} | {'RA':<8} | {'SourceFile'}")
            print("=" * 100)
            
            cursor.execute(
                "SELECT TOP 10 ID, Date, Shift, Part, Operation, TR, RA, SourceFile "
                "FROM BearingInspections "
                "ORDER BY ID DESC"
            )
            
            for row in cursor.fetchall():
                db_id, date, shift, part, op, tr, ra, source = row
                print(f"{db_id:<5} | {str(date):<12} | {str(shift):<5} | {str(part):<8} | {str(op):<12} | {str(tr):<8} | {str(ra):<8} | {str(source)}")
            print("=" * 100)
            
except Exception as e:
    print(f"\n[ERROR] Failed to query SQL Server Express database: {e}")
