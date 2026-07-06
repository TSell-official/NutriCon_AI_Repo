"""PDF Generation Service for NutriCon AI."""

from fpdf import FPDF
import json
import os

class NutriConPDF(FPDF):
    def header(self):
        self.set_font('helvetica', 'B', 15)
        self.set_text_color(234, 88, 12) # orange-600
        self.cell(0, 10, 'NutriCon AI', 0, 1, 'C')
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('helvetica', 'I', 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

class PDFGenerator:
    @staticmethod
    def generate_plan_pdf(plan: dict, filename: str = "/tmp/plan.pdf"):
        pdf = NutriConPDF()
        pdf.add_page()
        
        pdf.set_font("helvetica", "B", 16)
        pdf.set_text_color(0, 0, 0)
        pdf.cell(0, 10, plan.get("title", "Meal Plan"), 0, 1, "C")
        pdf.set_font("helvetica", "", 12)
        pdf.cell(0, 10, plan.get("description", ""), 0, 1, "C")
        pdf.ln(10)
        
        items_raw = plan.get("items_json", "[]")
        weekly_plan = json.loads(items_raw) if isinstance(items_raw, str) else items_raw
        
        for day in weekly_plan:
            pdf.set_font("helvetica", "B", 14)
            pdf.set_text_color(249, 115, 22) # orange-500
            pdf.cell(0, 10, f"Day {day.get('day', '')}", 0, 1, "L")
            
            for item in day.get('items', []):
                pdf.set_font("helvetica", "B", 11)
                pdf.set_text_color(0, 0, 0)
                pdf.cell(0, 8, f"{item.get('time_slot', '')} - {item.get('title', '')}", 0, 1, "L")
                
                recipe = item.get("recipe", {})
                pdf.set_font("helvetica", "", 10)
                pdf.set_text_color(100, 100, 100)
                macros = f"Cals: {recipe.get('calories')} | P: {recipe.get('protein')}g | C: {recipe.get('carbs')}g | F: {recipe.get('fat')}g"
                pdf.cell(0, 6, macros, 0, 1, "L")
                pdf.ln(4)
                
            pdf.ln(5)
            
        pdf.output(filename)
        return filename

    @staticmethod
    def generate_pantry_pdf(pantry_items: list[dict], filename: str = "/tmp/pantry.pdf"):
        pdf = NutriConPDF()
        pdf.add_page()
        
        pdf.set_font("helvetica", "B", 16)
        pdf.set_text_color(0, 0, 0)
        pdf.cell(0, 10, "Pantry Inventory", 0, 1, "C")
        pdf.ln(10)
        
        pdf.set_font("helvetica", "B", 12)
        pdf.cell(80, 10, "Item", 1, 0, "C")
        pdf.cell(40, 10, "Quantity", 1, 0, "C")
        pdf.cell(70, 10, "Category", 1, 1, "C")
        
        pdf.set_font("helvetica", "", 11)
        for item in pantry_items:
            pdf.cell(80, 10, str(item.get("name", "")), 1, 0, "L")
            pdf.cell(40, 10, f"{item.get('quantity', '')} {item.get('unit', '')}", 1, 0, "C")
            pdf.cell(70, 10, str(item.get("category", "")), 1, 1, "C")
            
        pdf.output(filename)
        return filename
