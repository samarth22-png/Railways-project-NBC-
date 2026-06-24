"""
Field Extractor Module.

Responsibility:
- Parse structured fields and bearing parameters from raw text.
- Support both Bearing Quality Inspection Report and Grinding Machine Profile formats.
- Convert raw pages into individual part-level measurement records (one row per part).
- Validate types, dates, and measurement values.
"""

import re
import datetime
from typing import Dict, Any, List


def clean_doubled_text(text: str) -> str:
    """
    Cleans up bold overlay duplicate characters (e.g. 'ROUNDNESS' extracted as 'RROOUUNNDDNNEESSSS').
    Processes word by word.
    """
    cleaned_lines = []
    for line in text.split("\n"):
        parts = line.split()
        cleaned_parts = []
        for part in parts:
            if len(part) >= 4 and all(part[i] == part[i+1] for i in range(0, len(part) - 1, 2)):
                cleaned_parts.append(part[::2])
            else:
                cleaned_parts.append(part)
        cleaned_lines.append(" ".join(cleaned_parts))
    return "\n".join(cleaned_lines)


class FieldExtractor:
    """
    Parses and structures parameters from text data dynamically.
    """

    def __init__(self, raw_text: str):
        """
        Initialize the extractor with the text extracted from the document.
        
        Args:
            raw_text (str): Raw text content from PDF reader or OCR.
        """
        self.raw_text = raw_text

    def extract_bearing_parameters(self, file_name: str = "") -> List[Dict[str, Any]]:
        """
        Parse and return a list of structured records.
        
        Returns:
            List[Dict[str, Any]]: List of parsed fields matching the final Excel schema.
        """
        text = self.raw_text

        # Detect report format
        if "BEARING QUALITY" in text or "NBC" in text:
            return self._parse_bearing_quality_report(text, file_name)
        elif "Modified Profile" in text or "PGI2000" in text or "ROUNDNESS" in text or "RROOUUNNDDNNEESSSS" in text:
            return self._parse_grinding_report(text, file_name)
        else:
            return self._parse_generic_report(text, file_name)

    def _clean_field(self, val: str) -> str:
        """Helper to strip spaces and clean up carriage returns."""
        return val.strip() if val else ""

    def _parse_bearing_quality_report(self, text: str, file_name: str = "") -> List[Dict[str, Any]]:
        """Parses the NBC Bearing Quality Inspection format into the new schema."""
        # Date
        date_match = re.search(r"Inspection Date:\s*([\d\-]+)", text)
        date_str = self._clean_field(date_match.group(1)) if date_match else ""
        if not date_str:
            date_match = re.search(r"Inspection Date\s+([\d\-]+)", text)
            date_str = self._clean_field(date_match.group(1)) if date_match else ""

        year = ""
        month = ""
        if date_str:
            parts = date_str.split("-")
            if len(parts) == 3:
                day = parts[0].zfill(2)
                mon = parts[1].zfill(2)
                yr = parts[2]
                date_str = f"{day}-{mon}-{yr}"
                year = yr
                try:
                    month_name = datetime.date(int(yr), int(mon), 1).strftime("%B").upper()
                    month = f"{month_name}-{yr}"
                except Exception:
                    month = ""

        # Ra & Rz
        ra_match = re.search(r"Surface Roughness Ra\s+([\d\.]+)", text)
        ra = self._clean_field(ra_match.group(1)) if ra_match else ""

        # Shift
        shift = "A"
        shift_match = re.search(r"Shift\s*([a-zA-Z0-9])", file_name, re.IGNORECASE)
        if shift_match:
            shift = shift_match.group(1).upper()

        processed_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        record = {
            "Year": year,
            "Month": month,
            "Date": date_str,
            "Shift": shift,
            "Part": "inner",
            "Operation": "BORE",
            "TR": ra,
            "RA": ra,
            "PT": "",
            "Curvature": "",
            "SourceFile": file_name,
            "ProcessedAt": processed_at
        }
        return [record]

    def _parse_grinding_report(self, text: str, file_name: str = "") -> List[Dict[str, Any]]:
        """Parses the Grinding Machine format (one row per unique part code)."""
        # Pre-clean duplicate/bold text artifacts
        text = clean_doubled_text(text)

        # Extract first valid date as a document-level global fallback
        global_date = ""
        all_dates = re.findall(r"(\d{1,2}-\d{1,2}-\d{4})", text)
        if all_dates:
            global_date = all_dates[0]
        else:
            # Fallback to search dots or slashes
            date_match = re.search(r"\b(\d{1,2}[\./\-]\d{1,2}[\./\-]\d{2,4})\b", text)
            if date_match:
                global_date = date_match.group(1).replace(".", "-").replace("/", "-")

        # Split text into pages
        pages = re.split(r"--- PAGE \d+ ---", text)
        pages = [p for p in pages if p.strip()]

        if not pages:
            pages = [text]

        # Extract shift from filename
        shift = "A"
        shift_match = re.search(r"Shift\s*([a-zA-Z0-9])", file_name, re.IGNORECASE)
        if shift_match:
            shift = shift_match.group(1).upper()

        # Group data page by unique part name
        grouped_data = {}

        for page in pages:
            # 1. Part Name Extraction
            part_name = ""
            part_match = re.search(r"Modified Profile\s+(.*?)\s+-\s+", page)
            if part_match:
                part_name = self._clean_field(part_match.group(1))
            
            if not part_name:
                for line in page.split("\n"):
                    line = line.strip()
                    if "X-" in line:
                        m = re.search(r"(\b[a-zA-Z0-9\.\s\-]+?X-[a-zA-Z0-9\-]+)", line)
                        if m:
                            cand = m.group(1).strip()
                            if not any(k in cand.lower() for k in ["axis", "date", "time", "creation", "parameters", "line"]):
                                cand = re.sub(r"(?:\s+\d{1,2}[\./\-]\d{1,2}[\./\-]\d{2,4}).*$", "", cand).strip()
                                cand = re.sub(r"(?:\s+[\d\.]+mm).*$", "", cand).strip()
                                if len(cand) > 5:
                                    part_name = cand
                                    break
            
            if not part_name:
                continue

            # Normalize part name (TRK DD -> TRK D)
            part_name = part_name.replace("TRK DD", "TRK D")

            if part_name not in grouped_data:
                grouped_data[part_name] = {
                    "date": "",
                    "time": "",
                    "ra": "",
                    "rt": "",
                    "pt": "",
                    "roundness": "",
                    "curvature": ""
                }

            # 2. Date & Time from timestamps
            timestamps = re.findall(r"(\d{1,2}-\d{1,2}-\d{4})\s+(\d{2}:\d{2}:\d{2})", page)
            if timestamps:
                if not grouped_data[part_name]["date"]:
                    grouped_data[part_name]["date"] = timestamps[0][0]
                if not grouped_data[part_name]["time"]:
                    grouped_data[part_name]["time"] = timestamps[0][1]
            else:
                date_match = re.search(r"(\d{1,2}-\d{1,2}-\d{4})", page)
                if date_match and not grouped_data[part_name]["date"]:
                    grouped_data[part_name]["date"] = date_match.group(1)
                time_match = re.search(r"\b(\d{2}:\d{2}:\d{2})\b", page)
                if time_match and not grouped_data[part_name]["time"]:
                    grouped_data[part_name]["time"] = time_match.group(1)

            # 3. Ra & Rt & Pt & Roundness
            ra_match = re.search(r"Ra\s+([\d\.]+)", page)
            if not ra_match:
                ra_match = re.search(r"Ra\b.*?\b([\d\.]+)\s*(?:m|µm|um|u\s*m)", page, re.IGNORECASE)
            if ra_match and not grouped_data[part_name]["ra"]:
                grouped_data[part_name]["ra"] = ra_match.group(1)

            rt_match = re.search(r"Rt\s+([\d\.]+)", page)
            if not rt_match:
                rt_match = re.search(r"Rt\b.*?\b([\d\.]+)\s*(?:m|µm|um|u\s*m)", page, re.IGNORECASE)
            if rt_match and not grouped_data[part_name]["rt"]:
                grouped_data[part_name]["rt"] = rt_match.group(1)

            pt_match = re.search(r"Pt\s+([\d\.]+)", page)
            if pt_match and not grouped_data[part_name]["pt"]:
                grouped_data[part_name]["pt"] = pt_match.group(1)

            roundness_match = re.search(r"Roundness<>\s*([\d\.]+)", page)
            if roundness_match and not grouped_data[part_name]["roundness"]:
                grouped_data[part_name]["roundness"] = roundness_match.group(1)

        # Build records
        records = []
        for part, vals in grouped_data.items():
            date_str = vals["date"] if vals["date"] else global_date
            year = ""
            month = ""
            if date_str:
                parts = date_str.split("-")
                if len(parts) == 3:
                    day = parts[0].zfill(2)
                    mon = parts[1].zfill(2)
                    yr = parts[2]
                    date_str = f"{day}-{mon}-{yr}"
                    year = yr
                    try:
                        month_name = datetime.date(int(yr), int(mon), 1).strftime("%B").upper()
                        month = f"{month_name}-{yr}"
                    except Exception:
                        month = ""

            # Classify Part: inner or outer
            desc = part.upper()
            if "BORE" in desc or "C.B." in desc or "FACE" in desc or "IR" in desc:
                part_type = "inner"
            elif "OD" in desc or "OR" in desc:
                part_type = "outer"
            else:
                part_type = "inner"

            # Operation mapping
            if "BORE" in desc or "C.B." in desc:
                operation = "BORE"
            elif "TRK" in desc:
                if "OR" in desc or "OUTER" in desc:
                    operation = "OR-TRK"
                else:
                    operation = "IR-TRK"
            elif "FACE" in desc:
                operation = "CUP-FACE"
            elif "OD" in desc:
                operation = "CUP-OD"
            else:
                operation = part.split("X-")[0].strip()

            # Determine TR: Roundness is priority, else Rt
            tr = vals["roundness"] if vals["roundness"] else vals["rt"]

            processed_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            records.append({
                "Year": year,
                "Month": month,
                "Date": date_str,
                "Shift": shift,
                "Part": part_type,
                "Operation": operation,
                "TR": tr,
                "RA": vals["ra"],
                "PT": vals["pt"],
                "Curvature": vals["curvature"],
                "SourceFile": file_name,
                "ProcessedAt": processed_at
            })

        return records

    def _parse_generic_report(self, text: str, file_name: str = "") -> List[Dict[str, Any]]:
        """A generic regex-based fallback extractor matching the new schema."""
        date_match = re.search(r"\b(\d{1,2}[-/\.]\d{1,2}[-/\.]\d{4})\b", text)
        date = date_match.group(1) if date_match else ""
        year = ""
        month = ""
        if date:
            parts = re.split(r"[-/\.]", date)
            if len(parts) == 3:
                day = parts[0].zfill(2)
                mon = parts[1].zfill(2)
                yr = parts[2]
                date = f"{day}-{mon}-{yr}"
                year = yr
                try:
                    month_name = datetime.date(int(yr), int(mon), 1).strftime("%B").upper()
                    month = f"{month_name}-{yr}"
                except Exception:
                    month = ""

        ra_match = re.search(r"Ra\s*[:\s]*([\d\.]+)", text)
        ra = ra_match.group(1) if ra_match else ""

        rt_match = re.search(r"Rt\s*[:\s]*([\d\.]+)", text)
        rt = rt_match.group(1) if rt_match else ""

        pt_match = re.search(r"Pt\s*[:\s]*([\d\.]+)", text)
        pt = pt_match.group(1) if pt_match else ""

        roundness_match = re.search(r"Roundness<>\s*([\d\.]+)", text)
        tr = roundness_match.group(1) if roundness_match else rt

        shift = "A"
        shift_match = re.search(r"Shift\s*([a-zA-Z0-9])", file_name, re.IGNORECASE)
        if shift_match:
            shift = shift_match.group(1).upper()

        processed_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        record = {
            "Year": year,
            "Month": month,
            "Date": date,
            "Shift": shift,
            "Part": "inner",
            "Operation": "BORE",
            "TR": tr,
            "RA": ra,
            "PT": pt,
            "Curvature": "",
            "SourceFile": file_name,
            "ProcessedAt": processed_at
        }
        return [record]

    def validate_fields(self, data: Dict[str, Any]) -> bool:
        """
        Verify that fields conform to expected formats.
        
        Args:
            data (Dict[str, Any]): Dictionary of extracted fields.
            
        Returns:
            bool: True if data is valid, False otherwise.
        """
        if not data.get("Date"):
            return False

        for measure in ["TR", "RA", "PT"]:
            val = data.get(measure)
            if val:
                try:
                    float(val)
                except ValueError:
                    return False
        return True
