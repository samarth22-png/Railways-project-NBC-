import sys
from unittest.mock import MagicMock

# Mock pyodbc in sys.modules so the import of SQLWriter doesn't fail if pyodbc is not installed
mock_pyodbc = MagicMock()
sys.modules['pyodbc'] = mock_pyodbc

import unittest
from src.db_writer import SQLWriter


class TestSQLWriter(unittest.TestCase):
    """
    Checks that SQLWriter correctly establishes connection, formats records, and executes queries.
    """

    def test_append_records_batch(self):
        # Setup mocks
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_pyodbc.connect.return_value = mock_conn
        mock_conn.__enter__.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor
        mock_cursor.__enter__.return_value = mock_cursor
        
        # Reset mock histories
        mock_pyodbc.reset_mock()
        mock_conn.reset_mock()
        mock_cursor.reset_mock()

        
        writer = SQLWriter("dummy_connection_string")
        records = [
            {
                "Year": "2026",
                "Month": "JUNE-2026",
                "Date": "07-06-2026",
                "Shift": "A",
                "Part": "inner",
                "Operation": "BORE",
                "TR": "0.724",
                "RA": "0.0155",
                "PT": "0.5001",
                "Curvature": "",
                "SourceFile": "report1.pdf",
                "ProcessedAt": "2026-06-09 16:40:00"
            }
        ]
        
        writer.append_records_batch(records)
        
        # Verify call to connect
        mock_pyodbc.connect.assert_called_once_with("dummy_connection_string")
        
        # Verify query and parameters
        mock_cursor.executemany.assert_called_once()
        call_args = mock_cursor.executemany.call_args[0]
        query = call_args[0]
        params = call_args[1]
        
        self.assertIn("INSERT INTO BearingInspections", query)
        self.assertEqual(len(params), 1)
        self.assertEqual(params[0], (
            "2026", "JUNE-2026", "07-06-2026", "A", "inner", "BORE", 
            0.724, 0.0155, 0.5001, None, "report1.pdf", "2026-06-09 16:40:00"
        ))
        mock_conn.commit.assert_called_once()



if __name__ == '__main__':
    unittest.main()
