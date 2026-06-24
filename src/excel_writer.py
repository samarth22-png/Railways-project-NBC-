"""
Excel Writer Module.

Responsibility:
- Append new rows of structured parameters to a target spreadsheet.
- Create spreadsheet if it doesn't already exist with appropriate headers.
- Format Excel cells (e.g., auto-fit columns).
- Maintain consistent column ordering and ensure missing parameters are blank.
"""

import os
from typing import Dict, Any, List
import pandas as pd


class ExcelWriter:
    """
    Appends and formats inspection data into Microsoft Excel using the redesigned schema.
    """

    COLUMNS = [
        "Year",
        "Month",
        "Date",
        "Shift",
        "Part",
        "Operation",
        "TR",
        "RA",
        "PT",
        "Curvature",
        "SourceFile",
        "ProcessedAt"
    ]

    def __init__(self, output_path: str, sheet_name: str = "Inspections"):
        """
        Initialize the Excel writer.
        
        Args:
            output_path (str): Target Excel file path.
            sheet_name (str): WorkSheet name.
        """
        self.output_path = output_path
        self.sheet_name = sheet_name

    def append_record(self, data: Dict[str, Any]) -> None:
        """
        Append a single structured record into the Excel sheet.
        
        Args:
            data (Dict[str, Any]): Dictionary containing parameters.
        """
        self.append_records_batch([data])

    def append_records_batch(self, data_list: List[Dict[str, Any]]) -> None:
        """
        Append a batch of structured records to the Excel sheet.
        
        Args:
            data_list (List[Dict[str, Any]]): List of records.
        """
        if not data_list:
            return

        # Ensure directory exists
        dir_name = os.path.dirname(self.output_path)
        if dir_name:
            os.makedirs(dir_name, exist_ok=True)

        # Normalize keys in records to match schema columns
        normalized_records = []
        for item in data_list:
            record = {}
            for col in self.COLUMNS:
                # Store blank for missing or NaN values
                val = item.get(col, "")
                if pd.isna(val):
                    val = ""
                record[col] = val
            normalized_records.append(record)

        df_new = pd.DataFrame(normalized_records, columns=self.COLUMNS)

        if os.path.exists(self.output_path):
            try:
                # Read existing sheet if present
                with pd.ExcelFile(self.output_path, engine="openpyxl") as xls:
                    if self.sheet_name in xls.sheet_names:
                        df_old = pd.read_excel(xls, sheet_name=self.sheet_name, engine="openpyxl")
                        # Align columns
                        df_old = df_old.reindex(columns=self.COLUMNS)
                        # Concat old and new records
                        df_combined = pd.concat([df_old, df_new], ignore_index=True)
                    else:
                        df_combined = df_new
            except Exception:
                # Fallback in case the sheet cannot be read
                df_combined = df_new
        else:
            df_combined = df_new

        # Write out
        with pd.ExcelWriter(self.output_path, engine="openpyxl", mode="w") as writer:
            df_combined.to_excel(writer, sheet_name=self.sheet_name, index=False)
            
            # Auto-adjust column widths for readability
            workbook = writer.book
            worksheet = writer.sheets[self.sheet_name]
            for col in worksheet.columns:
                max_len = max(len(str(cell.value or '')) for cell in col)
                col_letter = col[0].column_letter
                worksheet.column_dimensions[col_letter].width = max(max_len + 3, 10)
