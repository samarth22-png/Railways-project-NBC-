"""
Database Writer Module.

Responsibility:
- Establish a connection to SQL Server Express 2025 using pyodbc.
- Perform batch insert of parsed records into the database.
- Cleanly handle NULL values and type conversion for metrics.
"""

import pyodbc
from typing import List, Dict, Any

class SQLWriter:
    """
    Handles connection and batch insertion of bearing records into SQL Server Express 2025.
    """
    def __init__(self, connection_string: str):
        """
        Initialize the SQL writer with a connection string.
        """
        self.connection_string = connection_string

    def append_records_batch(self, data_list: List[Dict[str, Any]]) -> None:
        """
        Append a batch of structured records to the SQL Server database.
        
        Args:
            data_list (List[Dict[str, Any]]): List of parsed inspection records.
        """
        if not data_list:
            return

        query = """
        INSERT INTO BearingInspections (
            [Year], [Month], [Date], [Shift], [Part], [Operation], 
            [TR], [RA], [PT], [Curvature], [SourceFile], [ProcessedAt]
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        # Prepare parameters list
        data_tuples = []
        for item in data_list:
            # Safely parse float values
            def safe_float(val):
                if val is None or str(val).strip() == "":
                    return None
                try:
                    return float(val)
                except ValueError:
                    return None

            data_tuples.append((
                item.get("Year") or None,
                item.get("Month") or None,
                item.get("Date") or None,
                item.get("Shift") or None,
                item.get("Part") or None,
                item.get("Operation") or None,
                safe_float(item.get("TR")),
                safe_float(item.get("RA")),
                safe_float(item.get("PT")),
                item.get("Curvature") or None,
                item.get("SourceFile") or None,
                item.get("ProcessedAt") or None
            ))

        with pyodbc.connect(self.connection_string) as conn:
            with conn.cursor() as cursor:
                cursor.executemany(query, data_tuples)
                conn.commit()
