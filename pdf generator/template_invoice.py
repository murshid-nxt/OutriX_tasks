import json
from fpdf import FPDF
from datetime import datetime
import platform, subprocess, os
from pathlib import Path

class InvoicePDF(FPDF):
    def __init__(self, template, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.template = template

    def header(self):
        comp = self.template.get("company", {})
        self.set_font("Arial", "B", 16)
        self.cell(0, 10, self.template["layout"].get("page_title", "INVOICE"), ln=True, align="C")
        self.ln(6)

    def footer(self):
        self.set_y(-20)
        self.set_font("Arial", "I", 9)
        footer = self.template["layout"].get("footer_note", "")
        if footer:
            self.multi_cell(0, 5, footer, align="C")
        self.set_y(-12)
        self.set_font("Arial", "I", 8)
        self.cell(0, 8, f"Page {self.page_no()}", align="C")

def load_template(path="invoice_template.json"):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def format_currency(amount, symbol):
    return f"{symbol}{amount:,.2f}"

def generate_from_template(template_path, invoice_data, save_dir="."):
    template = load_template(template_path)
    layout = template["layout"]
    currency = layout.get("currency", "$")

    pdf = InvoicePDF(template)
    pdf.add_page()

    # Company block
    comp = template["company"]
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 6, comp["name"], ln=True)
    pdf.set_font("Arial", size=10)
    for line in comp["address"]:
        pdf.cell(0, 5, line, ln=True)
    pdf.ln(6)

    # Invoice info
    pdf.set_font("Arial", size=11)
    pdf.cell(0, 6, f"Invoice No: {invoice_data['invoice_no']}", ln=True)
    pdf.cell(0, 6, f"Date: {invoice_data['date']}", ln=True)
    pdf.cell(0, 6, f"Bill To: {invoice_data['client']['name']}", ln=True)
    for l in invoice_data["client"].get("address", []):
        pdf.cell(0, 5, l, ln=True)
    pdf.ln(6)

    # Table header
    pdf.set_font("Arial", "B", 11)
    for col in layout["columns"]:
        pdf.cell(col["width"], 8, col["name"], border=1, align=col["align"])
    pdf.ln()

    # Table rows
    total = 0
    pdf.set_font("Arial", size=11)
    for desc, qty, price in invoice_data["items"]:
        line_total = qty * price
        total += line_total
        pdf.cell(layout["columns"][0]["width"], 8, desc, border=1)
        pdf.cell(layout["columns"][1]["width"], 8, str(qty), border=1, align="C")
        pdf.cell(layout["columns"][2]["width"], 8, format_currency(price, currency), border=1, align="R")
        pdf.cell(layout["columns"][3]["width"], 8, format_currency(line_total, currency), border=1, align="R")
        pdf.ln()

    # Total row
    pdf.set_font("Arial", "B", 12)
    span_width = sum(c["width"] for c in layout["columns"][:-1])
    pdf.cell(span_width, 10, "Total", border=1)
    pdf.cell(layout["columns"][-1]["width"], 10, format_currency(total, currency), border=1, align="R")

    # Save file
    date_str = invoice_data['date']
    pattern = layout["filename_pattern"]
    filename = pattern.format(invoice_no=invoice_data['invoice_no'], date=date_str)
    save_dir = Path(save_dir)
    save_dir.mkdir(exist_ok=True)
    fullpath = save_dir / filename
    pdf.output(str(fullpath))

    # Open PDF automatically
    try:
        if platform.system() == "Windows":
            os.startfile(fullpath)
        elif platform.system() == "Darwin":
            subprocess.run(["open", str(fullpath)])
        else:
            subprocess.run(["xdg-open", str(fullpath)])
    except:
        pass

    return str(fullpath)

if __name__ == "__main__":
    invoice_data = {
        "invoice_no": "INV-2002",
        "date": datetime.now().strftime("%Y-%m-%d"),
        "client": {
            "name": "John Doe",
            "address": ["45 Customer Lane", "ClientCity, State"]
        },
        "items": [
            ("Website design", 1, 400.00),
            ("Hosting (1 year)", 1, 60.00),
            ("Maintenance", 2, 30.00)
        ]
    }
    path = generate_from_template("invoice_template.json", invoice_data, save_dir="output_invoices")
    print("Invoice saved:", path)
