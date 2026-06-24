"""
Bearing Inspection Automation System Orchestrator.

Responsibility:
- Orchestrate parsing pipeline: Ingestion -> Reader -> Extractor -> Validator -> Writer.
- Process a single PDF report or a folder of PDF reports specified by the input path.
- Do not copy, move, or archive the input PDF files.
"""

import argparse
import os
import shutil
import time
import traceback
import sys
from typing import List, Dict, Any

# Ensure project root is in python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.config_manager import ConfigManager
from src.logger_util import setup_logger
from src.pdf_reader import PDFReader
from src.ocr_engine import OCREngine
from src.field_extractor import FieldExtractor
from src.excel_writer import ExcelWriter

# --- PASTE YOUR DEFAULT PDF FILE PATH HERE ---
INPUT_FILE_PATH = r"C:\Users\Samarth\Downloads\std room reports\std room reports"
# Individual file examples for reference:
# "C:\Users\Samarth\Downloads\std room reports\std room reports\STD-RBJ-Grinding-20260609-Shift A-150981.pdf"
# "C:\Users\Samarth\Downloads\std room reports\std room reports\STD-RBJ-Grinding-20260609-Shift A-151011.pdf"
# "C:\Users\Samarth\Downloads\std room reports\std room reports\STD-RBJ-Grinding-20260609-Shift A-151021.pdf"
# "C:\Users\Samarth\Downloads\std room reports\std room reports\STD-RBJ-Grinding-20260609-Shift A-151031.pdf"
# "C:\Users\Samarth\Downloads\std room reports\std room reports\STD-RBJ-Grinding-20260609-Shift A-151041.pdf"
# "C:\Users\Samarth\Downloads\std room reports\std room reports\STD-RBJ-Grinding-20260609-Shift A-151091.pdf"




def process_file(file_path: str, config: ConfigManager, logger, ocr_engine: OCREngine) -> List[Dict[str, Any]]:
    """
    Ingest, parse, and validate a single PDF report in place. Returns valid records.
    """
    logger.info(f"--- Starting processing for: {os.path.basename(file_path)} ---")
    valid_records = []
    try:
        # 1. Initialize Reader
        reader = PDFReader(file_path)
        
        # 2. Scanned vs Digital Check and text extraction
        if reader.is_scanned_pdf():
            logger.info("PDF Type detected: SCANNED. Converting to images and performing OCR...")
            images = ocr_engine.convert_pdf_to_images(file_path)
            raw_text = ocr_engine.extract_text_from_images(images)
        else:
            logger.info("PDF Type detected: DIGITAL/NATIVE. Extracting text directly...")
            raw_text = reader.extract_text()
            
        # 3. Extract parameters
        extractor = FieldExtractor(raw_text)
        records = extractor.extract_bearing_parameters(file_name=os.path.basename(file_path))
        
        # 4. Validate fields
        for r in records:
            if extractor.validate_fields(r):
                valid_records.append(r)
            else:
                logger.warning(f"Validation FAILED for record in {os.path.basename(file_path)}: {r}")
        
        if valid_records:
            logger.info(f"Validation SUCCESS for {len(valid_records)} records in {os.path.basename(file_path)}. Extracted: {valid_records}")
        else:
            logger.warning(f"No valid records extracted from {os.path.basename(file_path)}.")
            
    except Exception as e:
        logger.error(f"Error processing file {file_path}: {e}")
        logger.error(traceback.format_exc())
        
    return valid_records


def main():
    parser = argparse.ArgumentParser(description="Bearing Inspection Automation Pipeline")
    parser.add_argument("file_path", nargs="?", default=None, help="Path to the PDF file or folder to process")
    
    args = parser.parse_args()
    
    input_path = args.file_path if args.file_path else INPUT_FILE_PATH
    
    if not input_path:
        print("Error: No PDF file or folder path specified. Please paste the path into INPUT_FILE_PATH inside main.py, or pass it as an argument.", file=sys.stderr)
        sys.exit(1)
        
    if not os.path.exists(input_path):
        print(f"Error: Specified path does not exist: {input_path}", file=sys.stderr)
        sys.exit(1)
        
    # Load configuration
    config = ConfigManager("config/settings.yaml")
    
    # Configure logging
    log_dir = config.get("paths.log_dir", "logs")
    log_file = os.path.join(log_dir, "bearing_inspection.log")
    logger = setup_logger("bearing_inspection", log_file=log_file)
    
    # Configure output Excel
    output_dir = config.get("paths.output_dir", "output")
    excel_path = os.path.join(output_dir, config.get("excel.filename", "bearing_inspection_data.xlsx"))
    sheet_name = config.get("excel.sheet_name", "Inspections")
    excel_writer = ExcelWriter(excel_path, sheet_name=sheet_name)
    
    # Configure OCR
    ocr_engine = OCREngine(config.config_data)
    
    logger.info("=== Bearing Inspection Automation Pipeline Initialized ===")
    
    all_records = []
    pdf_files = []
    
    if os.path.isdir(input_path):
        logger.info(f"Processing directory: {input_path}")
        pdf_files = [
            os.path.join(input_path, f)
            for f in os.listdir(input_path)
            if f.lower().endswith('.pdf')
        ]
        if not pdf_files:
            logger.info("No PDF files found in specified directory.")
        else:
            logger.info(f"Found {len(pdf_files)} PDF files to process.")
            pdf_files = sorted(pdf_files)
    else:
        logger.info(f"Processing file: {input_path}")
        pdf_files = [input_path]
        
    for file_path in pdf_files:
        records = process_file(file_path, config, logger, ocr_engine)
        all_records.extend(records)
        
    if all_records:
        # 1. Write to Excel
        try:
            excel_writer.append_records_batch(all_records)
            logger.info(f"Successfully added {len(all_records)} records to Excel.")
        except PermissionError:
            logger.critical(f"Permission denied when writing to Excel sheet '{excel_path}'. Please close the Excel file if it is open and try again.")
            print(f"\nERROR: Permission denied when writing to Excel. Please CLOSE the Excel sheet '{excel_path}' and run the script again.\n", file=sys.stderr)
            sys.exit(1)
        except Exception as write_err:
            logger.critical(f"Failed to write records to Excel: {write_err}")
            print(f"\nERROR: Failed to write records to Excel: {write_err}\n", file=sys.stderr)
            sys.exit(1)

        # 2. Write to SQL Server Express Database
        db_config = config.get("database", {})
        if db_config.get("enabled", False):
            try:
                from src.db_writer import SQLWriter
                db_writer = SQLWriter(db_config.get("connection_string"))
                db_writer.append_records_batch(all_records)
                logger.info(f"Successfully added {len(all_records)} records to SQL Server Express.")
                print(f"\nSUCCESS: Added {len(all_records)} records to SQL Server Express.\n")
            except Exception as db_err:
                logger.error(f"Failed to write records to database: {db_err}")
                print(f"\nERROR: Failed to write records to Database: {db_err}\n", file=sys.stderr)
    else:
        logger.warning("No valid records were extracted from any of the files.")
        
    logger.info("=== Processing Completed ===")



if __name__ == "__main__":
    main()