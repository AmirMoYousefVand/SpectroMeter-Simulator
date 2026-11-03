"""
Microsoft Word (.docx) Laboratory Report Exporter with Native OMML Equations.
Exports professional scientific reports matching laboratory optical standards:
- Native Microsoft Office Math (OMML) blocks (<m:oMath>) rendered natively in Word equation editor
- Theoretical derivations of Fraunhofer diffraction and Cauchy prism dispersion
- Apparatus specifications and alignment parameters
- Experimental observations table with dual Vernier readings and error analysis
- Hydrogen Balmer series and Rydberg constant calculations
"""

import os
import math
from datetime import datetime
from typing import Dict, Any, List, Optional
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

from physics.spectrometer_model import SpectrometerModel
from physics.grating_engine import GratingEngine
from physics.constants import SpectralSource, RYDBERG_CONSTANT_H


class DocxEquationExporter:
    """Generates professional scientific laboratory reports in Word format with native math equations."""

    @staticmethod
    def _apply_persian_run_font(run, font_name: str = "B Nazanin"):
        """Sets complex-script font for runs containing Persian text."""
        try:
            rPr = run._r.get_or_add_rPr()
            rFonts = parse_xml(f'<w:rFonts {nsdecls("w")} w:ascii="Arial" w:hAnsi="Arial" w:cs="{font_name}"/>')
            rPr.append(rFonts)
        except Exception:
            pass

    @staticmethod
    def _apply_bidi_to_paragraph(paragraph):
        """Sets right-to-left bidi direction on a paragraph for proper Persian reading order."""
        try:
            pPr = paragraph._p.get_or_add_pPr()
            pPr.append(parse_xml(f'<w:bidi {nsdecls("w")}/>'))
        except Exception:
            pass

    @staticmethod
    def _apply_bidi_to_table(table):
        """Sets right-to-left visual column layout on a Word table."""
        try:
            tblPr = table._tbl.tblPr
            tblPr.append(parse_xml(f'<w:bidiVisual {nsdecls("w")}/>'))
        except Exception:
            pass

    @staticmethod
    def _add_omml_equation(paragraph, omml_inner_xml: str):
        """Appends a native Microsoft Office Math (OMML) block into a python-docx paragraph."""
        ns = 'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"'
        full_xml = f'<m:oMath {ns}>{omml_inner_xml}</m:oMath>'
        element = parse_xml(full_xml)
        paragraph._p.append(element)

    @classmethod
    def export_report(
        cls,
        filepath: str,
        model: SpectrometerModel,
        grating_engine: GratingEngine,
        source: SpectralSource,
        measurements: List[Dict[str, Any]],
        is_persian: bool = True,
        optic_mode: str = "grating",
        prism_engine: Optional[Any] = None
    ):
        """
        Builds and saves the complete laboratory report into a .docx document.
        Safe against missing keys in measurement dictionaries and supports both Grating and Prism modes.
        """
        doc = Document()

        # Set 0.8-inch margins
        for s in doc.sections:
            s.top_margin = Inches(0.8)
            s.bottom_margin = Inches(0.8)
            s.left_margin = Inches(0.85)
            s.right_margin = Inches(0.85)

        # Scientific Palette
        col_primary = RGBColor(14, 116, 144)    # Deep Cyan (#0E7490)
        col_secondary = RGBColor(51, 65, 85)   # Slate 700 (#334155)
        col_accent = RGBColor(180, 83, 9)      # Warm Amber (#B45309)

        is_prism = (optic_mode == "prism") or any(m.get("optic_mode") == "prism" for m in measurements)

        # ----------------------------------------------------------------------
        # 1. Document Title & Metadata Header
        # ----------------------------------------------------------------------
        title_p = doc.add_paragraph()
        title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if is_persian:
            cls._apply_bidi_to_paragraph(title_p)
            if is_prism:
                title_text = "گزارش آزمایش اسپکترومتر اپتیکی و پاشندگی منشور شیشه‌ای"
            else:
                title_text = "گزارش آزمایش اسپکترومتر اپتیکی و توری پراش"
        else:
            if is_prism:
                title_text = "Optical Spectrometer & Glass Prism Dispersion Laboratory Report"
            else:
                title_text = "Optical Spectrometer & Diffraction Grating Laboratory Report"

        run_title = title_p.add_run(title_text)
        run_title.font.name = "Arial"
        run_title.font.size = Pt(18)
        run_title.font.bold = True
        run_title.font.color.rgb = col_primary
        if is_persian:
            cls._apply_persian_run_font(run_title, "B Titr")

        sub_p = doc.add_paragraph()
        sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if is_persian:
            cls._apply_bidi_to_paragraph(sub_p)
            sub_text = "دانشگاه فرهنگیان — پردیس شهید باهنر اراک | پاییز ۱۴۰۵\nآزمایشگاه اپتیک و فیزیک مدرن — پژوهشگر و توسعه‌دهنده: امیرمحمد یوسف‌وند"
        else:
            sub_text = "Farhangian University, Pardis Shahid Bahonar Arak — Fall 2026\nOptics & Modern Physics Laboratory — Author: Amirmohammad Yousefvand"

        run_sub = sub_p.add_run(sub_text)
        run_sub.font.name = "Arial"
        run_sub.font.size = Pt(10.5)
        run_sub.font.color.rgb = col_secondary
        if is_persian:
            cls._apply_persian_run_font(run_sub, "B Nazanin")

        date_p = doc.add_paragraph()
        date_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run_date = date_p.add_run(datetime.now().strftime("%Y-%m-%d  %H:%M"))
        run_date.font.name = "Arial"
        run_date.font.size = Pt(9)
        run_date.font.italic = True
        run_date.font.color.rgb = RGBColor(120, 120, 120)

        doc.add_paragraph()  # Spacer

        # ----------------------------------------------------------------------
        # 2. Apparatus Specifications Table
        # ----------------------------------------------------------------------
        h1 = doc.add_paragraph()
        if is_persian:
            cls._apply_bidi_to_paragraph(h1)
            h1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            h1_text = "۱. مشخصات فنی دستگاه و قطعات آزمایشگاهی"
        else:
            h1.alignment = WD_ALIGN_PARAGRAPH.LEFT
            h1_text = "1. Apparatus & Optical Specifications"

        r_h1 = h1.add_run(h1_text)
        r_h1.font.size = Pt(13)
        r_h1.font.bold = True
        r_h1.font.color.rgb = col_primary
        if is_persian:
            cls._apply_persian_run_font(r_h1, "B Titr")

        if is_prism and prism_engine:
            specs = [
                ("چشمه نوری گسیلی (Light Source)" if is_persian else "Spectral Light Source", f"{source.name_fa} ({source.name_en})"),
                ("عنصر پاشنده روی میز مدرج" if is_persian else "Dispersive Optic Element", "منشور متساوی‌الاضلاع شیشه‌ای (A = ۶۰°)" if is_persian else "Equilateral Glass Prism (A = 60.0°)"),
                ("جنس شیشه و مدل پاشندگی" if is_persian else "Glass & Dispersion Model", f"{getattr(prism_engine, 'glass_type', 'Flint Glass')} — Cauchy Relation: n(λ) = A + B/λ²"),
                ("ضرایب تجربی رابطه کوشی" if is_persian else "Cauchy Empirical Constants", f"A = {getattr(prism_engine, 'cauchy_A', 1.620):.4f} , B = {getattr(prism_engine, 'cauchy_B_nm2', 12500.0):.1f} nm²"),
                ("فاصله کانونی کولیماتور و تلسکوپ" if is_persian else "Lens Focal Lengths", "f_coll = 178 mm , f_tele = 178 mm"),
                ("دقت قرائت دایره مدرج و ورنیه" if is_persian else "Vernier Precision", "1' (One Arcminute = 1/60°)"),
                ("فاصله زاویه‌ای دو ورنیه متقابل" if is_persian else "Dual Vernier Separation", "180° Diametrically Opposite"),
            ]
        else:
            specs = [
                ("چشمه نوری گسیلی (Light Source)" if is_persian else "Spectral Light Source", f"{source.name_fa} ({source.name_en})"),
                ("عنصر پاشنده روی میز مدرج" if is_persian else "Dispersive Optic Element", "توری پراش بازتابی/عبوری تخت" if is_persian else "Plane Diffraction Grating"),
                ("ثابت گام توری (Grating Constant d)" if is_persian else "Grating Constant (d)", f"{grating_engine.d_nm:.2f} nm  ({grating_engine.lines_per_mm:.0f} lines/mm)"),
                ("پهنای باریکه روشن‌شده (Illuminated Beam)" if is_persian else "Illuminated Width", f"{grating_engine.beam_width_mm:.1f} mm  (N_total ≈ {grating_engine.illuminated_lines_Nt:.0f} lines)"),
                ("فاصله کانونی کولیماتور و شیئی (Focal Lengths)" if is_persian else "Lens Focal Lengths", "f_coll = 178 mm , f_tele = 178 mm"),
                ("دقت قرائت دایره مدرج و ورنیه (Vernier Precision)" if is_persian else "Vernier Precision", "1' (One Arcminute = 1/60°)"),
                ("فاصله زاویه‌ای دو ورنیه (Vernier Separation)" if is_persian else "Dual Vernier Separation", "180° Diametrically Opposite"),
            ]

        spec_table = doc.add_table(rows=len(specs), cols=2)
        spec_table.alignment = WD_TABLE_ALIGNMENT.CENTER
        spec_table.autofit = False
        if is_persian:
            cls._apply_bidi_to_table(spec_table)

        for i, (param, val) in enumerate(specs):
            row = spec_table.rows[i]
            row.cells[0].text = param
            row.cells[1].text = val
            p0 = row.cells[0].paragraphs[0]
            p1 = row.cells[1].paragraphs[0]
            if is_persian:
                cls._apply_bidi_to_paragraph(p0)
                cls._apply_bidi_to_paragraph(p1)
                p0.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            if p0.runs:
                p0.runs[0].font.bold = True
                p0.runs[0].font.size = Pt(9.5)
                if is_persian:
                    cls._apply_persian_run_font(p0.runs[0], "B Nazanin")
            if p1.runs:
                p1.runs[0].font.size = Pt(9.5)
                if is_persian:
                    cls._apply_persian_run_font(p1.runs[0], "B Nazanin")

        doc.add_paragraph()

        # ----------------------------------------------------------------------
        # 3. Theoretical Derivations & OMML Math Equations
        # ----------------------------------------------------------------------
        h2 = doc.add_paragraph()
        if is_persian:
            cls._apply_bidi_to_paragraph(h2)
            h2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            h2_text = "۲. مبانی نظری، روابط تحلیلی و فرمول‌های حاکم"
        else:
            h2.alignment = WD_ALIGN_PARAGRAPH.LEFT
            h2_text = "2. Theoretical Foundations & Mathematical Formulations"

        r_h2 = h2.add_run(h2_text)
        r_h2.font.size = Pt(13)
        r_h2.font.bold = True
        r_h2.font.color.rgb = col_primary
        if is_persian:
            cls._apply_persian_run_font(r_h2, "B Titr")

        if is_prism:
            # Prism Equations
            p_eq1 = doc.add_paragraph()
            if is_persian:
                cls._apply_bidi_to_paragraph(p_eq1)
            p_eq1.add_run("معادله شکست منشور در زاویه انحراف کمینه (D_min):" if is_persian else "Prism Angle of Minimum Deviation (D_min):")
            eq_p1 = doc.add_paragraph()
            eq_p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
            # OMML: n = sin((A + D_min)/2) / sin(A/2) = 2 * sin((60° + D_min)/2)
            omml_p1 = (
                '<m:r><m:t>n = </m:t></m:r>'
                '<m:f><m:num><m:r><m:t>sin(</m:t></m:r>'
                '<m:f><m:num><m:r><m:t>A + </m:t></m:r><m:sSub><m:e><m:r><m:t>D</m:t></m:r></m:e><m:sub><m:r><m:t>min</m:t></m:r></m:sub></m:sSub></m:num>'
                '<m:den><m:r><m:t>2</m:t></m:r></m:den></m:f>'
                '<m:r><m:t>)</m:t></m:r></m:num>'
                '<m:den><m:r><m:t>sin(</m:t></m:r>'
                '<m:f><m:num><m:r><m:t>A</m:t></m:r></m:num><m:den><m:r><m:t>2</m:t></m:r></m:den></m:f>'
                '<m:r><m:t>)</m:t></m:r></m:den></m:f>'
                '<m:r><m:t> = 2·sin(</m:t></m:r>'
                '<m:f><m:num><m:r><m:t>60° + </m:t></m:r><m:sSub><m:e><m:r><m:t>D</m:t></m:r></m:e><m:sub><m:r><m:t>min</m:t></m:r></m:sub></m:sSub></m:num>'
                '<m:den><m:r><m:t>2</m:t></m:r></m:den></m:f>'
                '<m:r><m:t>)</m:t></m:r>'
            )
            cls._add_omml_equation(eq_p1, omml_p1)

            p_eq2 = doc.add_paragraph()
            if is_persian:
                cls._apply_bidi_to_paragraph(p_eq2)
            p_eq2.add_run("رابطه پاشندگی تجربی کوشی شیشه منشور:" if is_persian else "Cauchy Empirical Glass Dispersion Relation:")
            eq_p2 = doc.add_paragraph()
            eq_p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
            # OMML: n(λ) = A + B / λ^2
            omml_p2 = (
                '<m:r><m:t>n(λ) = A + </m:t></m:r>'
                '<m:f><m:num><m:r><m:t>B</m:t></m:r></m:num>'
                '<m:den><m:sSup><m:e><m:r><m:t>λ</m:t></m:r></m:e><m:sup><m:r><m:t>2</m:t></m:r></m:sup></m:sSup></m:den></m:f>'
            )
            cls._add_omml_equation(eq_p2, omml_p2)

        else:
            # Grating Equations
            p_eq1 = doc.add_paragraph()
            if is_persian:
                cls._apply_bidi_to_paragraph(p_eq1)
            p_eq1.add_run("معادله اصلی توری پراش (شرط تداخل سازنده):" if is_persian else "Primary Diffraction Grating Equation:")
            eq_p1 = doc.add_paragraph()
            eq_p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
            # OMML: d * sin(θ_m) = m * λ
            omml_1 = (
                '<m:r><m:t>d·sin(</m:t></m:r>'
                '<m:sSub><m:e><m:r><m:t>θ</m:t></m:r></m:e><m:sub><m:r><m:t>m</m:t></m:r></m:sub></m:sSub>'
                '<m:r><m:t>) = m·λ   ⟹   λ = </m:t></m:r>'
                '<m:f><m:num><m:r><m:t>d·sin(θ)</m:t></m:r></m:num><m:den><m:r><m:t>m</m:t></m:r></m:den></m:f>'
            )
            cls._add_omml_equation(eq_p1, omml_1)

            p_eq2 = doc.add_paragraph()
            if is_persian:
                cls._apply_bidi_to_paragraph(p_eq2)
            p_eq2.add_run("توان تفکیک توری بر اساس معیار ریلی:" if is_persian else "Resolving Power (Rayleigh Criterion):")
            eq_p2 = doc.add_paragraph()
            eq_p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
            # OMML: R = λ / Δλ = m * N_t
            omml_2 = (
                '<m:r><m:t>R = </m:t></m:r>'
                '<m:f><m:num><m:r><m:t>λ</m:t></m:r></m:num><m:den><m:r><m:t>Δλ</m:t></m:r></m:den></m:f>'
                '<m:r><m:t> = |m|·</m:t></m:r>'
                '<m:sSub><m:e><m:r><m:t>N</m:t></m:r></m:e><m:sub><m:r><m:t>total</m:t></m:r></m:sub></m:sSub>'
            )
            cls._add_omml_equation(eq_p2, omml_2)

            if source.id == "H":
                p_eq3 = doc.add_paragraph()
                if is_persian:
                    cls._apply_bidi_to_paragraph(p_eq3)
                p_eq3.add_run("رابطه سری بالمر هیدروژن و ثابت ریدبرگ:" if is_persian else "Balmer Series & Rydberg Constant:")
                eq_p3 = doc.add_paragraph()
                eq_p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
                # OMML: 1 / λ = R_H * (1/4 - 1/n^2)
                omml_3 = (
                    '<m:f><m:num><m:r><m:t>1</m:t></m:r></m:num><m:den><m:r><m:t>λ</m:t></m:r></m:den></m:f>'
                    '<m:r><m:t> = </m:t></m:r>'
                    '<m:sSub><m:e><m:r><m:t>R</m:t></m:r></m:e><m:sub><m:r><m:t>H</m:t></m:r></m:sub></m:sSub>'
                    '<m:r><m:t>·(</m:t></m:r>'
                    '<m:f><m:num><m:r><m:t>1</m:t></m:r></m:num><m:den><m:r><m:t>4</m:t></m:r></m:den></m:f>'
                    '<m:r><m:t> - </m:t></m:r>'
                    '<m:f><m:num><m:r><m:t>1</m:t></m:r></m:num><m:den><m:sSup><m:e><m:r><m:t>n</m:t></m:r></m:e><m:sup><m:r><m:t>2</m:t></m:r></m:sup></m:sSup></m:den></m:f>'
                    '<m:r><m:t>)</m:t></m:r>'
                )
                cls._add_omml_equation(eq_p3, omml_3)

        doc.add_paragraph()

        # ----------------------------------------------------------------------
        # 4. Experimental Measurements Table
        # ----------------------------------------------------------------------
        h3 = doc.add_paragraph()
        if is_persian:
            cls._apply_bidi_to_paragraph(h3)
            h3.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            h3_text = "۳. جدول مشاهدات و داده‌های اندازه‌گیری آزمایشگاهی"
        else:
            h3.alignment = WD_ALIGN_PARAGRAPH.LEFT
            h3_text = "3. Experimental Observations & Measurements Table"

        r_h3 = h3.add_run(h3_text)
        r_h3.font.size = Pt(13)
        r_h3.font.bold = True
        r_h3.font.color.rgb = col_primary
        if is_persian:
            cls._apply_persian_run_font(r_h3, "B Titr")

        if not measurements:
            p_empty = doc.add_paragraph()
            if is_persian:
                cls._apply_bidi_to_paragraph(p_empty)
            p_empty.add_run("(هیچ داده‌ای در جدول آزمایش ثبت نشده است)" if is_persian else "(No measurements recorded)")
        else:
            headers = [
                "ردیف" if is_persian else "#",
                "نام خط" if is_persian else "Line",
                "حالت / مرتبه" if is_persian else "Mode / Order",
                "ورنیه ۱" if is_persian else "Vernier 1",
                "ورنیه ۲" if is_persian else "Vernier 2",
                "زاویه انحراف θ" if is_persian else "Dev Angle θ",
                "مقدار تجربی" if is_persian else "Calc Value",
                "مقدار مرجع" if is_persian else "Ref Value",
                "درصد خطا" if is_persian else "Error %"
            ]

            table = doc.add_table(rows=len(measurements) + 1, cols=len(headers))
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            table.autofit = False
            if is_persian:
                cls._apply_bidi_to_table(table)

            hdr_cells = table.rows[0].cells
            for j, h_text in enumerate(headers):
                hdr_cells[j].text = h_text
                p = hdr_cells[j].paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                if is_persian:
                    cls._apply_bidi_to_paragraph(p)
                if p.runs:
                    p.runs[0].font.bold = True
                    p.runs[0].font.size = Pt(8.5)
                    p.runs[0].font.color.rgb = RGBColor(255, 255, 255)
                    if is_persian:
                        cls._apply_persian_run_font(p.runs[0], "B Nazanin")

                # Background color for header
                shading = parse_xml(r'<w:shd {} w:fill="0E7490"/>'.format(nsdecls('w')))
                hdr_cells[j]._tc.get_or_add_tcPr().append(shading)

            for i, row_data in enumerate(measurements):
                row_cells = table.rows[i + 1].cells

                # 1. Index
                idx_val = row_data.get("index", i + 1)
                row_cells[0].text = str(idx_val)

                # 2. Line Name
                row_cells[1].text = str(row_data.get("line_name", "--"))

                # 3. Mode / Order
                mode_tag = row_data.get("mode_tag")
                if not mode_tag:
                    order_val = row_data.get("order_m", 1)
                    mode_tag = f"m={order_val}"
                row_cells[2].text = str(mode_tag)

                # 4. Vernier 1
                row_cells[3].text = str(row_data.get("v1_str", "--"))

                # 5. Vernier 2
                row_cells[4].text = str(row_data.get("v2_str", "--"))

                # 6. Deviation Angle
                dev_deg = row_data.get("dev_deg", 0.0)
                try:
                    dev_str = f"{float(dev_deg):.2f}°"
                except Exception:
                    dev_str = f"{dev_deg}"
                row_cells[5].text = dev_str

                # 7. Calculated Value
                calc_val = row_data.get("calc_val_str")
                if calc_val is None:
                    if "calc_wl_nm" in row_data and row_data["calc_wl_nm"]:
                        calc_val = f"{float(row_data['calc_wl_nm']):.2f}"
                    elif "calc_n" in row_data and row_data["calc_n"]:
                        calc_val = f"n={float(row_data['calc_n']):.4f}"
                    else:
                        calc_val = "--"
                row_cells[6].text = str(calc_val)

                # 8. Reference Value
                true_val = row_data.get("true_val_str")
                if true_val is None:
                    if "true_wl_nm" in row_data and row_data["true_wl_nm"]:
                        true_val = f"{float(row_data['true_wl_nm']):.2f}"
                    elif "true_n" in row_data and row_data["true_n"]:
                        true_val = f"n={float(row_data['true_n']):.4f}"
                    else:
                        true_val = "--"
                row_cells[7].text = str(true_val)

                # 9. Relative Error
                err_val = row_data.get("error_percent", 0.0)
                try:
                    err_str = f"{float(err_val):.2f}%"
                except Exception:
                    err_str = f"{err_val}%"
                row_cells[8].text = err_str

                # Style row cells
                for col_idx, c in enumerate(row_cells):
                    p = c.paragraphs[0]
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    if is_persian:
                        cls._apply_bidi_to_paragraph(p)
                    if p.runs:
                        p.runs[0].font.size = Pt(8.5)
                        if is_persian:
                            cls._apply_persian_run_font(p.runs[0], "B Nazanin")

        doc.add_paragraph()

        # ----------------------------------------------------------------------
        # 5. Error Analysis & Conclusion
        # ----------------------------------------------------------------------
        h4 = doc.add_paragraph()
        if is_persian:
            cls._apply_bidi_to_paragraph(h4)
            h4.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            h4_text = "۴. تحلیل تجربی خطا و نتیجه‌گیری"
        else:
            h4.alignment = WD_ALIGN_PARAGRAPH.LEFT
            h4_text = "4. Error Analysis & Physical Conclusion"

        r_h4 = h4.add_run(h4_text)
        r_h4.font.size = Pt(13)
        r_h4.font.bold = True
        r_h4.font.color.rgb = col_primary
        if is_persian:
            cls._apply_persian_run_font(r_h4, "B Titr")

        conc_p = doc.add_paragraph()
        if is_persian:
            cls._apply_bidi_to_paragraph(conc_p)
            conc_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            conc_text = (
                "۱. میانگین‌گیری از قرائت‌های دو ورنیه متقابل (۱۸۰ درجه) خطای ناشی از عدم انطباق محور چرخش با مرکز دایره مدرج (Eccentricity Error) را به‌طور کامل حذف می‌کند.\n"
                "۲. رابطه خطای نسبی محاسبه طول‌موج از بسط دیفرانسیلی معادله توری به دست می‌آید:\n"
                "   Δλ / λ = Δd / d + cot(θ) · Δθ\n"
                "۳. در مد منشور شیشه‌ای، ضریب شکست تجربی از زاویه انحراف کمینه (D_min) استخراج شده و توافق عالی با رابطه پاشندگی کوشی n(λ) = A + B/λ² صحت رفتار طیفی را اثبات می‌نماید.\n"
                "۴. تراز بودن دقیق سطح میز گونیومتر با پیچ‌های سه‌گانه زیرین (روش شوستر) تضمین می‌کند که باریکه نوری در تمام گستره چرخش افقی، عمود بر سطح المان اپتیکی باقی بماند."
            )
        else:
            conc_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            conc_text = (
                "1. Averaging readings from both diametrically opposite Verniers (V1 and V2) completely eliminates pivot eccentricity error.\n"
                "2. Relative wavelength measurement error formula from differential grating expansion: Δλ / λ = Δd / d + cot(θ) · Δθ.\n"
                "3. In glass prism mode, empirical refractive index determination via angle of minimum deviation (D_min) and verification against Cauchy dispersion confirms experimental fidelity.\n"
                "4. Proper spectrometer table leveling via Schuster's three-screw method ensures horizontal beam symmetry and eliminates slit slant across the entire angular span."
            )

        r_conc = conc_p.add_run(conc_text)
        r_conc.font.size = Pt(9.5)
        if is_persian:
            cls._apply_persian_run_font(r_conc, "B Nazanin")

        # Save document
        doc.save(filepath)
