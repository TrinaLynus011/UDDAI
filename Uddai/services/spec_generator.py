import json
import re
from copy import deepcopy
from typing import Any, Dict, Optional

import google.generativeai as genai

from config import settings

class SpecGenerator:
    """Silhouette-Aware Spec Generator using Gemini Text API"""
    
    def __init__(self):
        if settings.gemini_api_key:
            genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel(settings.gemini_text_model)
        
        # Silhouette-based design rules
        self.silhouette_rules = {
            "pear": {
                "neckline": {"type": "boat", "depth": "shallow", "width": "wide"},
                "sleeve": {"length": "3/4", "cut": "bell", "opening": "wide"},
                "bodice": {"fit": "fitted", "dart": "bust_dart", "waistline": "natural"},
                "panel": {"count": "4", "orientation": "vertical"},
                "hemline": {"shape": "A-line", "fall": "knee"},
                "motif": {"zone": "upper_bodice", "density": "high"}
            },
            "hourglass": {
                "neckline": {"type": "sweetheart", "depth": "medium", "width": "medium"},
                "sleeve": {"length": "short", "cut": "fitted", "opening": "narrow"},
                "bodice": {"fit": "fitted", "dart": "princess_seam", "waistline": "cinched"},
                "panel": {"count": "6", "orientation": "princess"},
                "hemline": {"shape": "pencil", "fall": "midi"},
                "motif": {"zone": "waist_accent", "density": "medium"}
            },
            "rectangle": {
                "neckline": {"type": "V-neck", "depth": "deep", "width": "narrow"},
                "sleeve": {"length": "sleeveless", "cut": "drop_shoulder", "opening": "wide"},
                "bodice": {"fit": "relaxed", "dart": "minimal", "waistline": "dropped"},
                "panel": {"count": "2", "orientation": "straight"},
                "hemline": {"shape": "straight", "fall": "hip"},
                "motif": {"zone": "vertical_center", "density": "low"}
            },
            "apple": {
                "neckline": {"type": "scoop", "depth": "medium", "width": "wide"},
                "sleeve": {"length": "long", "cut": "raglan", "opening": "fitted"},
                "bodice": {"fit": "empire", "dart": "under_bust", "waistline": "empire"},
                "panel": {"count": "3", "orientation": "empire_cut"},
                "hemline": {"shape": "flared", "fall": "below_hip"},
                "motif": {"zone": "lower_bodice", "density": "medium"}
            },
            "inverted_triangle": {
                "neckline": {"type": "halter", "depth": "shallow", "width": "narrow"},
                "sleeve": {"length": "cap", "cut": "set-in", "opening": "narrow"},
                "bodice": {"fit": "fitted_top_loose_bottom", "dart": "shoulder_dart", "waistline": "natural"},
                "panel": {"count": "4", "orientation": "A-line"},
                "hemline": {"shape": "flared", "fall": "knee"},
                "motif": {"zone": "hemline", "density": "high"}
            }
        }
        
        # Undertone color mapping
        self.undertone_colors = {
            "warm": ["coral", "peach", "golden_yellow", "rust", "olive_green"],
            "cool": ["navy", "emerald", "royal_blue", "magenta", "silver_gray"],
            "neutral": ["ivory", "taupe", "sage", "dusty_rose", "charcoal"],
            "olive": ["terracotta", "burnt_orange", "forest_green", "burgundy", "mustard"]
        }

        self.intent_schema = {
            "neckline": {"type": "", "depth": "", "width": ""},
            "sleeve": {"length": "", "cut": "", "opening": ""},
            "bodice": {"fit": "", "dart": "", "waistline": ""},
            "panel": {"count": "", "orientation": ""},
            "hemline": {"shape": "", "fall": ""},
            "motif": {"zone": "", "density": ""}
        }
    
    async def generate(self, silhouette_type: str, undertone: str, manual_selection: Optional[Dict] = None) -> Dict[str, Any]:
        """Generate garment specification JSON"""
        
        # Validate inputs
        if silhouette_type not in self.silhouette_rules:
            raise ValueError(f"Invalid silhouette_type: {silhouette_type}")
        
        if undertone not in self.undertone_colors:
            raise ValueError(f"Invalid undertone: {undertone}")
        
        base_spec = deepcopy(self.silhouette_rules[silhouette_type])

        prompt = f"""
You are a senior garment technical spec engineer.

Task:
Generate GARMENT INTENT JSON from silhouette and undertone only.
No body measurements are available.

Input:
- silhouette_type: {silhouette_type}
- undertone: {undertone}
- seed_intent: {json.dumps(base_spec, ensure_ascii=False)}

Return JSON using EXACT schema and keys:
{json.dumps(self.intent_schema, ensure_ascii=False)}

Rules:
1) Keep values concise and tailor-executable.
2) Ensure compatibility across neckline, sleeve, dart, panel and hemline.
3) Motif zone should not conflict with seam and dart zones.
4) Do not output markdown.
"""

        refined_spec = deepcopy(base_spec)
        if settings.gemini_api_key:
            try:
                response = self.model.generate_content(prompt)
                parsed = self._extract_json(response.text if hasattr(response, "text") else "")
                refined_spec = self._normalize_schema(parsed, fallback=base_spec)
            except Exception:
                refined_spec = deepcopy(base_spec)

        self._apply_manual_overrides(refined_spec, manual_selection or {})
        refined_spec["color_palette"] = self.undertone_colors[undertone]
        refined_spec["metadata"] = {
            "silhouette_type": silhouette_type,
            "undertone": undertone,
            "inference_mode": "silhouette_only"
        }
        return refined_spec

    @staticmethod
    def _extract_json(raw_text: str) -> Dict[str, Any]:
        if not raw_text:
            raise ValueError("Empty model response")

        cleaned = raw_text.strip().replace("```json", "").replace("```", "")
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            match = re.search(r"\{[\s\S]*\}", cleaned)
            if not match:
                raise
            return json.loads(match.group(0))

    def _normalize_schema(self, candidate: Dict[str, Any], fallback: Dict[str, Any]) -> Dict[str, Any]:
        result = deepcopy(self.intent_schema)
        for section, fields in result.items():
            fallback_section = fallback.get(section, {})
            candidate_section = candidate.get(section, {}) if isinstance(candidate, dict) else {}
            for key in fields:
                value = candidate_section.get(key)
                if value is None or value == "":
                    value = fallback_section.get(key, "")
                result[section][key] = str(value)
        return result

    @staticmethod
    def _apply_manual_overrides(spec: Dict[str, Any], manual_selection: Dict[str, Any]) -> None:
        if not manual_selection:
            return
        if manual_selection.get("sleeve"):
            spec["sleeve"]["length"] = str(manual_selection["sleeve"])
        if manual_selection.get("neckline"):
            spec["neckline"]["type"] = str(manual_selection["neckline"])
        if manual_selection.get("garment_length"):
            spec["hemline"]["fall"] = str(manual_selection["garment_length"])
        if manual_selection.get("motif_density"):
            spec["motif"]["density"] = str(manual_selection["motif_density"])
