import pdfplumber
import pandas as pd

pdf_file = "sample.pdf"

text = ""

with pdfplumber.open(pdf_file) as pdf:
    for page in pdf.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"

print("PDF Text Extracted Successfully!")

df = pd.DataFrame({"Extracted_Text": [text]})
df.to_excel("output/output.xlsx", index=False)

print("Excel file generated successfully!")