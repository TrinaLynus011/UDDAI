from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from pathlib import Path
from typing import Dict, Any
from datetime import datetime

from config import settings

class PDFExporter:
    """Export technical sketch and specifications to PDF"""
    
    def __init__(self):
        self.output_dir = Path(settings.pdf_output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def export(self, image_path: str, spec: Dict[str, Any], tech_prompt: str) -> str:
        """Export technical sketch with specifications to PDF"""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"tech_pack_{timestamp}.pdf"
        filepath = self.output_dir / filename
        
        # Create PDF
        c = canvas.Canvas(str(filepath), pagesize=A4)
        width, height = A4
        
        # Title
        c.setFont("Helvetica-Bold", 20)
        c.drawString(1*inch, height - 1*inch, "GARMENT TECHNICAL PACK")
        
        # Timestamp
        c.setFont("Helvetica", 10)
        c.drawString(1*inch, height - 1.3*inch, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Technical Sketch Image
        try:
            img = ImageReader(image_path)
            img_width = 6*inch
            img_height = 8*inch
            c.drawImage(img, 1*inch, height - 10*inch, width=img_width, height=img_height, preserveAspectRatio=True)
        except Exception as e:
            c.setFont("Helvetica", 12)
            c.drawString(1*inch, height - 3*inch, f"[Image not available: {e}]")
        
        # New page for specifications
        c.showPage()
        
        # Specifications
        c.setFont("Helvetica-Bold", 16)
        c.drawString(1*inch, height - 1*inch, "GARMENT SPECIFICATIONS")
        
        y_position = height - 1.5*inch
        c.setFont("Helvetica", 11)
        
        # Format and write specifications
        spec_text = self._format_spec(spec)
        for line in spec_text.split('\n'):
            if y_position < 1*inch:
                c.showPage()
                y_position = height - 1*inch
            c.drawString(1*inch, y_position, line)
            y_position -= 0.2*inch
        
        # New page for technical prompt
        c.showPage()
        c.setFont("Helvetica-Bold", 16)
        c.drawString(1*inch, height - 1*inch, "TECHNICAL PROMPT")
        
        y_position = height - 1.5*inch
        c.setFont("Courier", 9)
        
        # Write technical prompt
        for line in tech_prompt.split('\n'):
            if y_position < 1*inch:
                c.showPage()
                y_position = height - 1*inch
            c.drawString(0.5*inch, y_position, line[:100])  # Truncate long lines
            y_position -= 0.15*inch
        
        c.save()
        
        return str(filepath)
    
    def _format_spec(self, spec: Dict[str, Any]) -> str:
        """Format specification dictionary for PDF"""
        lines = []
        
        for section, details in spec.items():
            lines.append(f"\n{section.upper().replace('_', ' ')}:")
            if isinstance(details, dict):
                for key, value in details.items():
                    lines.append(f"  {key.replace('_', ' ').title()}: {value}")
            elif isinstance(details, list):
                lines.append(f"  {', '.join(details)}")
            else:
                lines.append(f"  {details}")
        
        return '\n'.join(lines)
