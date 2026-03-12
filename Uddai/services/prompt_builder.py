from typing import Dict, Any

class PromptBuilder:
    """Convert garment spec JSON into tailor-executable technical prompt"""
    
    def build(self, spec: Dict[str, Any]) -> str:
        """Build technical flat sketch prompt"""
        
        neckline = spec.get("neckline", {})
        sleeve = spec.get("sleeve", {})
        bodice = spec.get("bodice", {})
        panel = spec.get("panel", {})
        hemline = spec.get("hemline", {})
        motif = spec.get("motif", {})
        
        tech_prompt = f"""
    TASK: Generate an ANNOTATED TECHNICAL GARMENT FLAT SKETCH for TAILOR EXECUTION.

    VIEW:
    - Front and Back view, side-by-side.
    - White background only.

    DRAWING STYLE:
    - CAD line style drawing.
    - Black and white only.
    - Solid seam lines.
    - Dotted stitch lines.
    - Dashed inner lining lines.
    - Arrow-based cut direction and grain direction.

    GARMENT INTENT:
    - Neckline: type={neckline.get('type', 'crew')}, depth={neckline.get('depth', 'medium')}, width={neckline.get('width', 'medium')}
    - Sleeve: length={sleeve.get('length', 'short')}, cut={sleeve.get('cut', 'set-in')}, opening={sleeve.get('opening', 'fitted')}
    - Bodice: fit={bodice.get('fit', 'fitted')}, dart={bodice.get('dart', 'bust_dart')}, waistline={bodice.get('waistline', 'natural')}
    - Panel: count={panel.get('count', '2')}, orientation={panel.get('orientation', 'vertical')}
    - Hemline: shape={hemline.get('shape', 'straight')}, fall={hemline.get('fall', 'knee')}
    - Motif: zone={motif.get('zone', 'center')}, density={motif.get('density', 'medium')}

    MANDATORY LABELS (UPPERCASE):
    - NECKLINE
    - SLEEVE CUT
    - PANEL DIVISION
    - DART PLACEMENT
    - HEMLINE
    - MOTIF ZONE
    - FRONT VIEW
    - BACK VIEW

    ANNOTATION RULES:
    - Label neckline geometry and neckline depth line.
    - Label sleeve cut with directional arrows.
    - Label and number panel divisions.
    - Label dart placement with apex direction.
    - Outline motif placement zones only; do not draw motif art.
    - Label hemline shape and fall direction.

    STRICTLY AVOID:
    - Artistic shading.
    - Photorealism.
    - Rendering.
    - Stylization.

    OUTPUT:
    - Professional technical flat sketch suitable for tailor interpretation and construction planning.
    """
        
        return tech_prompt.strip()
