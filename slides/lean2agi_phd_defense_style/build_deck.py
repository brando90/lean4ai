#!/usr/bin/env python3
"""Build 15-slide Stanford PhD-defense-style deck (10 main + 5 backup) for brando90/lean4ai."""

from __future__ import annotations

import argparse
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
CHARTS = HERE / "charts"
DEFAULT_OUT = HERE / "lean2agi-informalized-lean-slides-with-backup-11-29-2026.pptx"

CRIMSON = RGBColor(0x8C, 0x15, 0x15)
CRIMSON_BG = RGBColor(0xFD, 0xF2, 0xF2)
CHARCOAL = RGBColor(0x1F, 0x29, 0x33)
BODY_TEXT = RGBColor(0x2E, 0x2D, 0x29)
SLATE = RGBColor(0x4B, 0x55, 0x63)
MUTED = RGBColor(0x64, 0x74, 0x8B)
CARD_BG = RGBColor(0xF8, 0xFA, 0xFC)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)
GREEN = RGBColor(0x16, 0x65, 0x34)
GREEN_BG = RGBColor(0xF0, 0xFD, 0xF4)
AMBER = RGBColor(0x92, 0x40, 0x0E)
AMBER_BG = RGBColor(0xFF, 0xFB, 0xEB)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT = "Helvetica Neue"
REPO_URL = "https://github.com/brando90/lean4ai"
PAPER_URL = f"{REPO_URL}/blob/main/latex_paper/lean2agi_tmlr_2026/00_main_arxiv.pdf"
RESULTS_URL = f"{REPO_URL}/blob/main/experiments/RESULTS.md"
COMMIT_SHA = "0ca10de"


def _set_notes(slide, text: str) -> None:
    notes = slide.notes_slide.notes_text_frame
    notes.text = text.strip()


def _add_rect(slide, x: float, y: float, w: float, h: float, fill: RGBColor,
              border: RGBColor | None = None, border_pt: float = 1.0, rounded: bool = False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.shadow.inherit = False
    if border is not None:
        shp.line.color.rgb = border
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    if rounded and len(shp.adjustments) > 0:
        shp.adjustments[0] = 0.04
    return shp


def _add_text(slide, x: float, y: float, w: float, h: float, text: str, *,
              size: float = 12.5, bold: bool = False, italic: bool = False,
              color: RGBColor = BODY_TEXT, align: PP_ALIGN = PP_ALIGN.LEFT,
              valign: MSO_ANCHOR = MSO_ANCHOR.TOP, line_spacing: float = 1.15) -> None:
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.03)
    tf.margin_right = Inches(0.03)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        p.space_after = Pt(2)
        run = p.add_run()
        run.text = line
        run.font.name = FONT
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = color


def _add_bullets(slide, x: float, y: float, w: float, h: float, items: list[tuple[str, str]], *,
                 size: float = 11.8, space_after: float = 5.0, lead_color: RGBColor = CHARCOAL) -> None:
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.03)
    tf.margin_right = Inches(0.03)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.line_spacing = 1.14
        p.space_after = Pt(space_after)
        if lead:
            r1 = p.add_run()
            r1.text = lead + " "
            r1.font.name = FONT
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = lead_color
        r2 = p.add_run()
        r2.text = body
        r2.font.name = FONT
        r2.font.size = Pt(size)
        r2.font.bold = False
        r2.font.color.rgb = BODY_TEXT


def _add_image_fit(slide, img_path: Path, x: float, y: float, max_w: float, max_h: float) -> None:
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    w = max_w
    h = w / ratio
    if h > max_h:
        h = max_h
        w = h * ratio
    ox = x + (max_w - w) / 2.0
    oy = y + (max_h - h) / 2.0
    slide.shapes.add_picture(str(img_path), Inches(ox), Inches(oy), width=Inches(w), height=Inches(h))


def _add_chrome(slide, title: str, subtitle: str, tag: str, source: str, takeaway: str | None = None) -> None:
    _add_rect(slide, 0, 0, 13.333, 0.06, CRIMSON)
    _add_text(slide, 0.55, 0.14, 9.6, 0.86, title, size=21.0, bold=True, color=CHARCOAL, line_spacing=1.08)

    # Corner role pill
    pill = _add_rect(slide, 10.38, 0.20, 2.40, 0.34, CRIMSON_BG, border=CRIMSON, border_pt=1.0, rounded=True)
    tf = pill.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = tag
    r.font.name = FONT
    r.font.size = Pt(9.5)
    r.font.bold = True
    r.font.color.rgb = CRIMSON

    _add_text(slide, 0.55, 1.00, 12.23, 0.30, subtitle, size=12.2, color=SLATE, line_spacing=1.05)
    _add_rect(slide, 0.55, 1.34, 12.23, 0.015, BORDER)

    if takeaway:
        _add_rect(slide, 0.55, 6.43, 12.23, 0.44, CRIMSON_BG, border=CRIMSON, border_pt=0.8, rounded=True)
        _add_text(slide, 0.68, 6.45, 11.98, 0.40, takeaway, size=12.0, bold=True, color=CRIMSON, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.05)

    _add_text(slide, 0.55, 6.95, 12.23, 0.40, source, size=8.6, color=MUTED, line_spacing=1.08)


def _style_table(table, col_widths: list[float], headers: list[str], rows: list[list[str]],
                 *, font_size: float = 10.5, header_fill: RGBColor = CRIMSON, right_cols: set[int] | None = None) -> None:
    right_cols = right_cols or set()
    for ci, w in enumerate(col_widths):
        table.columns[ci].width = Inches(w)

    for ci, htext in enumerate(headers):
        cell = table.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = header_fill
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf = cell.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.RIGHT if ci in right_cols else PP_ALIGN.LEFT
        r = p.add_run()
        r.text = htext
        r.font.name = FONT
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = WHITE

    for ri, row in enumerate(rows, start=1):
        bg = WHITE if ri % 2 == 1 else CARD_BG
        for ci, val in enumerate(row):
            cell = table.cell(ri, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.RIGHT if ci in right_cols else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = val
            r.font.name = FONT
            r.font.size = Pt(font_size - 0.3)
            r.font.bold = (ci == 0)
            r.font.color.rgb = CHARCOAL if ci == 0 else BODY_TEXT


def build_slide_01(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _add_rect(s, 0, 0, 0.24, 7.5, CRIMSON)
    _add_rect(s, 0.85, 1.15, 1.65, 0.06, CRIMSON)
    _add_text(s, 0.85, 0.78, 6.0, 0.30, "STANFORD RESEARCH TALK · NOVEMBER 29, 2026", size=10.5, bold=True, color=CRIMSON)

    _add_text(
        s, 0.85, 1.38, 11.7, 2.25,
        "Does Training on Informalized Lean Proofs\nImprove Natural-Language Math in LLMs?\nMostly Negative Results, and a Lean-Checked Fidelity Filter",
        size=28.0, bold=True, color=CHARCOAL, line_spacing=1.15
    )

    _add_text(
        s, 0.85, 3.78, 11.8, 0.45,
        "Brando Miranda (Stanford University)  ·  Soonho Kong (Amazon Web Services)  ·  Zhizhen Qin (Amazon Web Services)",
        size=13.8, bold=True, color=BODY_TEXT
    )
    _add_text(
        s, 0.85, 4.30, 11.8, 0.40,
        "LLMs = Large Language Models  |  Public-safe record (withheld 2024 industry scores omitted pending approval)",
        size=12.0, color=SLATE
    )

    _add_rect(s, 0.85, 5.05, 11.6, 1.35, CARD_BG, border=BORDER, border_pt=1.0, rounded=True)
    _add_bullets(s, 1.05, 5.18, 11.2, 1.10, [
        ("Target publication path (locked 11-27-2026):", "Stanford Library technical report first, then Transactions on Machine Learning Research (TMLR)."),
        ("Public repository & verified paper:", "github.com/brando90/lean4ai  (latex_paper/lean2agi_tmlr_2026/, commit 0ca10de; 10 main + 5 backup slides)."),
        ("Evidence discipline:", "Every metric labeled Lean-checked, benchmark score, or reading; no differential testing (no DT) in public runs."),
    ], size=11.5, space_after=4.0, lead_color=CRIMSON)

    _set_notes(s, f"""Title Slide — Date: 11-29-2026.
Paper: "Does Training on Informalized Lean Proofs Improve Natural-Language Math in LLMs? Mostly Negative Results, and a Lean-Checked Fidelity Filter".
Confirmed authors (locked 11-27-2026): Brando Miranda (first author, Stanford University, brando9@stanford.edu), Soonho Kong (Amazon Web Services, AWS), Zhizhen Qin (AWS).
Pending invitations (omitted from author block until confirmed): Joseph Rotella (Northeastern University), Leonardo de Moura.
CS 197 student authorship vs. acknowledgment remains an open decision; standalone CS 197 paper (latex_paper/lean4agi_cs197/) lists Brando Miranda senior/last and targets Stanford Library.
Privacy boundary: 2024 AWS internship benchmark scores and proprietary 8B model tables remain withheld pending written approval from Soonho Kong and Zhizhen Qin.
Sources: {PAPER_URL} (commit {COMMIT_SHA}), {RESULTS_URL}, {REPO_URL}/blob/main/experiments/lean2agi_tmlr_2026/qa.md.""")


def build_slide_02(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _add_chrome(
        s,
        "Prior informalization pipelines lack verified semantic\nfidelity and rely on stale or compile-only checks",
        "Informalization = converting Lean 4 proofs to natural-language problem-solution text. No differential testing (no DT).",
        "THE PROBLEM",
        "Sources: brando90/agi4lean (experiments/03_passk_small_models, Lean-checked); lean4ai experiments/lean_to_nl_modern_pilot_2026/; RESULTS.md (commit 0ca10de).",
        "Takeaway: Lean compilation checks syntax and types, not translation equivalence; modern Mathlib also drifted 18.3% from 2023 names."
    )

    # Two top metric cards
    _add_rect(s, 0.55, 1.55, 5.95, 2.25, CARD_BG, border=BORDER, border_pt=1.0, rounded=True)
    _add_text(s, 0.80, 1.72, 5.45, 0.72, "94.5%  (99.1% MiniF2F)", size=32.0, bold=True, color=CRIMSON)
    _add_text(s, 0.80, 2.48, 5.45, 1.15,
              "Mismatched-task ProofNet gold statements that still compile under Lean checking (exact match <= 0.3% at pass@1; Lean-checked, no DT).",
              size=12.5, color=BODY_TEXT, line_spacing=1.2)

    _add_rect(s, 6.83, 1.55, 5.95, 2.25, CARD_BG, border=BORDER, border_pt=1.0, rounded=True)
    _add_text(s, 7.08, 1.72, 5.45, 0.72, "18.3%  (9,130 / 50,021)", size=32.0, bold=True, color=CHARCOAL)
    _add_text(s, 7.08, 2.48, 5.45, 1.15,
              "Legacy 2023 Hugging Face formal split rows (Oct 2023 Mathlib, Lean v4.2.0-rc4) renamed or removed by Mathlib v4.35.0 (9,129/50,020 distinct); 1.5% (742) deprecated.",
              size=12.5, color=BODY_TEXT, line_spacing=1.2)

    # Bottom 3-column evidence discipline
    _add_rect(s, 0.55, 4.02, 12.23, 2.22, WHITE, border=BORDER, border_pt=1.0, rounded=True)
    _add_text(s, 0.78, 4.14, 11.8, 0.32, "Three strict evidence labels used throughout this study (compile rate ≠ mathematical gain)", size=13.0, bold=True, color=CHARCOAL)
    cols = [
        ("1 · Lean-checked", "Lean 4 actually compiles or proves equivalence (compile pass@k, round-trip survival). Proves type-checking or statement equivalence only.", GREEN),
        ("2 · Benchmark score", "Answer accuracy against a key on Hendrycks MATH, Grade School Math 8K (GSM8K), Putnam-AXIOM, or Massive Multitask Language Understanding (MMLU) subsets.", CHARCOAL),
        ("3 · Reading", "A human or Large Language Model (LLM) reads text for plausibility. Useful as pre-screen only; never reported as a verified pass rate.", AMBER),
    ]
    for i, (hdr, desc, col) in enumerate(cols):
        cx = 0.78 + i * 3.98
        _add_rect(s, cx, 4.56, 3.76, 1.48, CARD_BG, border=BORDER, border_pt=0.8, rounded=True)
        _add_text(s, cx + 0.14, 4.65, 3.48, 0.30, hdr, size=12.0, bold=True, color=col)
        _add_text(s, cx + 0.14, 4.98, 3.48, 0.98, desc, size=10.8, color=BODY_TEXT, line_spacing=1.15)

    _set_notes(s, f"""The Problem.
1) Compile-only checks fail to distinguish correct from unrelated translations: in the companion autoformalization study (brando90/agi4lean, experiments/03_passk_small_models/; Chan et al. 2025 arXiv:2502.15795), 94.5% of ProofNet gold statements taken from a different task still compile (99.1% on MiniF2F), while exact match with the true gold statement is at most 0.3% at pass@1 (Lean-checked, no DT).
2) Legacy 2023 Hugging Face formal split (Oct 2023 Mathlib, Lean v4.2.0-rc4) has drifted: across 50,021 rows (50,020 distinct names; 1 duplicate 'aux'), 9,130 rows (9,129 distinct, 18.3%) no longer exist in Mathlib v4.35.0 and 742 (1.5%) are deprecated.
3) Evidence discipline: every metric is tagged Lean-checked, benchmark score, or reading, and all public results here are no DT (no differential testing).
Sources: {RESULTS_URL}, {REPO_URL}/blob/main/experiments/lean_to_nl_modern_pilot_2026/README.md.""")


def build_slide_03(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _add_chrome(
        s,
        "Headline result: compile rates reach 99.5% trivially,\nwhile round-trip Lean filtering keeps 83.5% (167/200)",
        "All public 2026 measurements are Lean-checked with no differential testing (no DT). Downstream fine-tuning on survivors not yet run.",
        "HEADLINE RESULT",
        "Sources: brando90/agi4lean (03_passk_small_models); lean4ai experiments/qwen3_repro_2026_11_01/ & lean_to_nl_modern_pilot_2026/ (commit 0ca10de).",
        "Takeaway: Round-trip Lean verification yields 83.5% survival (an automated fidelity proxy pending human audit); 2024 fine-tuning claims remain withheld."
    )

    _add_image_fit(s, CHARTS / "fig1_headline_overview.png", 0.52, 1.50, 8.20, 4.75)

    _add_rect(s, 8.88, 1.52, 3.90, 4.72, CARD_BG, border=BORDER, border_pt=1.0, rounded=True)
    _add_text(s, 9.08, 1.66, 3.50, 0.34, "What the evidence shows & caveats", size=13.2, bold=True, color=CHARCOAL)
    _add_bullets(s, 9.08, 2.08, 3.50, 4.02, [
        ("Compile ≠ faithful:", "Qwen3-8B-Base hits 0.995 compile pass@100 on ProofNet-v3 (183 tasks), yet mismatched gold statements compile 94.5% of the time."),
        ("Round-trip survival:", "167/200 (83.5%, 95% Wilson confidence interval [CI: 77.7%, 88.0%], p-val=n/a) Mathlib v4.35.0 statements survive blind re-formalization (fidelity proxy)."),
        ("Caveat 1 (scope):", "The round-trip filter checks theorem statements only, not informal proof steps, and uses a single re-formalization attempt (+1 compile repair)."),
        ("Caveat 2 (training):", "Exploratory 2024 Amazon Web Services (AWS) fine-tuning tables remain withheld pending approval; no controlled modern training run exists yet."),
    ], size=10.8, space_after=6.5, lead_color=CRIMSON)

    _set_notes(s, f"""Headline Result.
Left panel: Mismatched ProofNet gold compiles 94.5%, mismatched MiniF2F gold compiles 99.1%, exact match at pass@1 <= 0.3% (brando90/agi4lean experiments/03_passk_small_models/, Lean-checked, no DT). Qwen3-8B-Base compile pass@100 on ProofNet-v3 test (183 tasks, N=100, Lean 4.15 + Mathlib, no DT) is 0.995 (99.5%).
Right panel: Modern Mathlib v4.35.0 round-trip pilot (n=200 statements, Lean-checked, no DT): 116 Tier 1 (definitional equality, 58.0%) + 51 Tier 2 (aesop/simp_all equivalence, 25.5%) = 167/200 (83.5%, 95% Wilson confidence interval [77.7%, 88.0%], p-val=n/a).
2024 industry fine-tuning evaluations remain mostly negative and withheld pending written approval from Soonho Kong and Zhizhen Qin.
Sources: {PAPER_URL}, {RESULTS_URL}.""")


def build_slide_04(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _add_chrome(
        s,
        "Method: blind re-formalization with file context\nand Lean 4 equivalence checking",
        "Replaces prose reading and compile-only checks with machine-checked statement equivalence in Mathlib v4.35.0 (no DT).",
        "METHOD",
        "Sources: latex_paper/lean2agi_tmlr_2026/sections/method.tex; experiments/lean_to_nl_modern_pilot_2026/file_context_roundtrip/README.md (commit 0ca10de).",
        "Takeaway: Requiring blind re-formalization plus definitional or tactic equivalence turns statement fidelity into a Lean-checked gate."
    )

    steps = [
        ("1 · File-context informalization",
         "Input: Mathlib v4.35.0 theorem + compact file extract (open namespaces, variable binders, local defs).\nOutput: natural-language statement + proof; strict no-Lean-code rule.",
         CHARCOAL, CARD_BG),
        ("2 · Blind re-formalization",
         "A second model sees ONLY the natural-language statement and file extract (never the original Lean theorem).\nIf compilation fails, one compiler-error repair round is allowed.",
         CHARCOAL, CARD_BG),
        ("3 · Lean 4 equivalence check",
         "Lean compares original vs. re-formalized statement in Mathlib v4.35.0:\n• Tier 1: definitional equality.\n• Tier 2: aesop or simp_all proof.",
         GREEN, GREEN_BG),
    ]
    for i, (hdr, body, col, bg) in enumerate(steps):
        sx = 0.55 + i * 4.18
        _add_rect(s, sx, 1.56, 3.86, 2.48, bg, border=col if i == 2 else BORDER, border_pt=1.2 if i == 2 else 1.0, rounded=True)
        _add_text(s, sx + 0.16, 1.70, 3.54, 0.36, hdr, size=13.0, bold=True, color=col)
        _add_text(s, sx + 0.16, 2.12, 3.54, 1.78, body, size=11.0, color=BODY_TEXT, line_spacing=1.20)
        if i < 2:
            _add_text(s, sx + 3.89, 2.55, 0.28, 0.40, "►", size=16.0, bold=True, color=CRIMSON, align=PP_ALIGN.CENTER)

    # Bottom criteria box
    _add_rect(s, 0.55, 4.28, 12.23, 1.98, WHITE, border=BORDER, border_pt=1.0, rounded=True)
    _add_text(s, 0.78, 4.40, 11.8, 0.32, "What counts as causal evidence for downstream natural-language math gain (missing from 2024 runs)", size=12.8, bold=True, color=CRIMSON)
    _add_bullets(s, 0.78, 4.78, 11.8, 1.40, [
        ("Matched controls & seeds:", "Identical optimization recipe across >= 2 seeds (e.g., 42, 43, 44) beating BOTH the untouched base model and a matched-size natural-language math corpus."),
        ("Direct corpus filtering:", "The Lean-checked round-trip filter must be applied directly to the training text used for fine-tuning (not only a 200-item pilot)."),
        ("License & toolchain hygiene:", "Claude-informalized corpora require a terms check (banned for Amazon model training 01-09-2025); public candidate is AI4M/leandojo-informalized or modern Mathlib."),
    ], size=11.0, space_after=4.5, lead_color=CHARCOAL)

    _set_notes(s, f"""Method — Lean-Checked Round-Trip Fidelity Filter.
Step 1: Writer receives the Lean declaration, source proof, and compact file context extract (covering opens, variables, local definitions) so missing context does not force guessing. Early 2024 prompts leaked Lean syntax until explicitly forbidden; prompts were not systematically tuned.
Step 2: An independent model (without seeing the original Lean statement) writes a new Lean 4 statement from the English text + file extract, with at most 1 compiler-error repair round.
Step 3: Lean 4 checks equivalence in Mathlib v4.35.0: Tier 1 = definitional equality; Tier 2 = automated equivalence via aesop or simp_all. Round-trip survival is an automated fidelity proxy pending human audit (weak automation can miss true paraphrases, while shared Mathlib names can hide an English definition error, as in survivor p167); proof steps are not checked.
Downstream evidence criteria: matched no-Lean natural-language control + untouched base + recorded hyperparameters + multiple seeds + license-clean data.
Sources: {PAPER_URL}, {REPO_URL}/blob/main/experiments/lean_to_nl_modern_pilot_2026/file_context_roundtrip/README.md.""")


def build_slide_05(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _add_chrome(
        s,
        "Result 1: ProofNet-v3 compile pass@100 reaches 0.967–0.995,\nproving syntax type-checking rather than semantic fidelity",
        "183 test tasks (UDACA/proofnet-v3-lean4), N = 100 samples/task, T = 0.7, top-p = 0.95, Lean 4.15 + Mathlib (Lean-checked, no DT).",
        "RESULT · COMPILE",
        "Sources: experiments/qwen3_repro_2026_11_01/README.md; experiments/RESULTS.md; brando90/agi4lean 03_passk_small_models/ (commit 0ca10de).",
        "Takeaway: Near-ceiling ProofNet compile pass@100 reflects Lean type-checking leniency (mismatched gold compiles 94.5%), not math gain."
    )

    _add_image_fit(s, CHARTS / "fig2_qwen3_passk.png", 0.50, 1.48, 6.75, 4.78)

    # Right column: table + checker audit card
    tbl_shape = s.shapes.add_table(4, 5, Inches(7.42), Inches(1.56), Inches(5.36), Inches(1.75))
    _style_table(
        tbl_shape.table,
        [1.76, 0.80, 0.80, 0.90, 1.10],
        ["Model", "pass@1", "pass@10", "pass@100", ">= 1 pass"],
        [
            ["Qwen3-1.7B-Base", "0.156", "0.582", "0.967", "177/183"],
            ["Qwen3-4B-Base", "0.234", "0.756", "0.989", "181/183"],
            ["Qwen3-8B-Base", "0.186", "0.657", "0.995", "182/183"],
        ],
        font_size=10.2,
        right_cols={1, 2, 3, 4}
    )

    _add_rect(s, 7.42, 3.50, 5.36, 2.74, CARD_BG, border=BORDER, border_pt=1.0, rounded=True)
    _add_text(s, 7.60, 3.62, 5.00, 0.32, "Controls & retracted batch audit (11-01-2026)", size=12.4, bold=True, color=CHARCOAL)
    _add_bullets(s, 7.60, 3.98, 5.00, 2.18, [
        ("Gold compile control:", "183/183 gold ProofNet-v3 statements compile under this exact checker."),
        ("Mismatched-task control:", "94.5% ProofNet / 99.1% MiniF2F mismatched gold statements still compile; pass@1 exact match <= 0.3% (agi4lean)."),
        ("Retracted 11-01-2026 batch:", "Morning run misattributed errors due to 1-line header offset, duplicate names, and unclosed comments; fixed and verified 1-by-1 (48/48, 48/48, 78/78)."),
        ("Scope & uncertainty:", "Point estimates only (95% CIs not computed in source); Lean 4.15, not v4.35.0."),
    ], size=10.3, space_after=4.5, lead_color=CRIMSON)

    _set_notes(s, f"""Result 1 — ProofNet-v3 Compile pass@k.
Benchmark: UDACA/proofnet-v3-lean4 test split, 183 tasks, N=100 samples/task, 3-shot prompt, T=0.7, top_p=0.95, top_k=50, max 512 new tokens, Brain Floating Point 16 (bf16), vLLM 0.21, seed 42, Lean 4.15.0 + Mathlib, skampere1 A100-80GB (free hardware, no paid Application Programming Interface [API], no DT).
Point estimates (unbiased pass@k, Chen et al. 2021; 95% CIs not computed in source):
- Qwen3-1.7B-Base: pass@1 0.156, pass@5 0.428, pass@10 0.582, pass@50 0.891, pass@100 0.967, 177/183 tasks >= 1 pass.
- Qwen3-4B-Base: pass@1 0.234, pass@5 0.589, pass@10 0.756, pass@50 0.977, pass@100 0.989, 181/183 tasks >= 1 pass.
- Qwen3-8B-Base: pass@1 0.186, pass@5 0.493, pass@10 0.657, pass@50 0.941, pass@100 0.995, 182/183 tasks >= 1 pass.
Gold checker control: 183/183 compile.
Retracted morning 11-01-2026 batch fixed after resolving batched line-offset, namespace collision, and open-comment bugs; spot-check agreement 1.7B 48/48, 4B 48/48, 8B 78/78.
Sources: {REPO_URL}/blob/main/experiments/qwen3_repro_2026_11_01/README.md, {RESULTS_URL}.""")


def build_slide_06(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _add_chrome(
        s,
        "Result 2: Lean-checked round-trip filtering retains\n167 of 200 modern Mathlib v4.35.0 statements (83.5%)",
        "95% Wilson confidence interval [77.7%, 88.0%], p-val = n/a (Lean-checked, no DT). Automated fidelity proxy pending human audit.",
        "RESULT · FIDELITY",
        "Sources: experiments/lean_to_nl_modern_pilot_2026/README.md; file_context_roundtrip/README.md; RESULTS.md (commit 0ca10de).",
        "Takeaway: Adding surrounding file context and Lean equivalence verification yields 83.5% round-trip survival (fidelity proxy), replacing LLM readings."
    )

    _add_image_fit(s, CHARTS / "fig3_roundtrip_breakdown.png", 0.50, 1.48, 7.10, 4.78)

    _add_rect(s, 7.78, 1.54, 5.00, 4.70, CARD_BG, border=BORDER, border_pt=1.0, rounded=True)
    _add_text(s, 7.98, 1.68, 4.60, 0.34, "Pilot findings, superseded reading & limits", size=12.8, bold=True, color=CHARCOAL)
    _add_bullets(s, 7.98, 2.08, 4.60, 4.02, [
        ("Compile pre-filter:", "245/299 stratified Mathlib v4.35.0 candidates (81.9%) compiled with sorry; the first 200 formed the pilot."),
        ("File context fixes omissions:", "Without surrounding file context, 157/200 pairs carried uncertainty flags; compact extracts supply needed opens and defs."),
        ("Supersedes LLM reading:", "An earlier model reading judged 196/200 statements OK (189/200 proofs OK); replaced by this Lean check."),
        ("Two-sided filter limits:", "29 unproved cases may reflect weak tactics (aesop/simp_all), while named Mathlib predicates can hide prose errors (e.g., p167)."),
        ("What is NOT verified yet:", "No check on informal proof text, no human audit yet, and no fine-tuning run on the 167 survivors."),
    ], size=10.6, space_after=6.0, lead_color=CRIMSON)

    _set_notes(s, f"""Result 2 — Modern Mathlib v4.35.0 Round-Trip Fidelity Pilot.
Stratified sample across 27 Mathlib areas (3-30 source lines, seed 2349, theorems unseen in 2023 LeanDojo Benchmark 4): 245/299 (81.9%) compiled with sorry; first 200 compiling declarations used.
Round-trip with compact file context (Lean v4.35.0, no DT):
- Tier 1 (definitional equality): 116/200 (58.0%)
- Tier 2 (aesop/simp_all equivalence): 51/200 (25.5%)
- Total surviving: 167/200 = 83.5%, 95% Wilson CI [77.7%, 88.0%], p-val=n/a.
- Non-surviving: 29 equivalence not proved (14.5%), 3 timeouts (1.5%), 1 did not compile (0.5%).
Note on p167 (IsRightContinuous.inv₀, reading): English gloss misstated right-continuity on arbitrary preorders while blind re-formalization restored IsRightContinuous, so 83.5% [77.7%, 88.0%] measures round-trip survival (fidelity proxy), not certified English fidelity.
Earlier model-reading audit (196/200 statement_ok, 3 unsure, 1 no; 189/200 proof_ok, 11 partly) is labeled reading and superseded by the Lean check.
Pilot cost noted in repo: ~1.1M subagent tokens (~5k tokens per kept pair) for the initial writing/reading pilot, plus ~0.9M subagent tokens and 9 Codex CLI calls for the file-context round-trip phase.
Sources: {REPO_URL}/blob/main/experiments/lean_to_nl_modern_pilot_2026/README.md, {RESULTS_URL}.""")


def build_slide_07(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _add_chrome(
        s,
        "Result 3: 18.3% of 2023 LeanDojo theorem names are gone\nin Mathlib v4.35.0, and 69.6% of v4.35.0 is unseen",
        "50,021 legacy Hugging Face rows (50,020 distinct; Lean v4.2.0-rc4) vs. 264,717 Mathlib v4.35.0 theorems (Benchmark 4).",
        "RESULT · STALENESS",
        "Sources: experiments/lean_to_nl_modern_pilot_2026/README.md; audit_summary.json; mathlib_v4.35.0_totals.txt (commit 0ca10de).",
        "Takeaway: Sample new informalization corpora directly from current Mathlib v4.35.0+ rather than 2023 LeanDojo dumps."
    )

    _add_image_fit(s, CHARTS / "fig4_mathlib_staleness.png", 0.52, 1.50, 8.20, 4.70)

    _add_rect(s, 8.88, 1.54, 3.90, 4.68, CARD_BG, border=BORDER, border_pt=1.0, rounded=True)
    _add_text(s, 9.08, 1.68, 3.50, 0.34, "Practical consequences for scaling", size=12.8, bold=True, color=CHARCOAL)
    _add_bullets(s, 9.08, 2.08, 3.50, 4.02, [
        ("33 minor Lean releases:", "2023 LeanDojo Benchmark 4 used Lean v4.2.0-rc4 (Oct 2023 Mathlib); current pilot uses Lean v4.35.0."),
        ("Empty Hugging Face field:", "All 50,021 entries in akjadhav/leandojo-lean4-formal-informal-strings-split carry formal names only with empty informal strings."),
        ("Pre-filter compile drops 18%:", "Pretty-printed standalone signatures fail elaboration 18.1% of the time (54/299 dropped before writing)."),
        ("Scaling recipe:", "Extract directly from Mathlib v4.35.0+ (184,248 unseen theorems), compile-check with sorry first, then run round-trip filtering."),
    ], size=10.7, space_after=6.5, lead_color=CRIMSON)

    _set_notes(s, f"""Result 3 — Mathlib v4.35.0 Staleness Audit.
LeanDojo Benchmark 4 (Zenodo 10114185, created 2023-11-06, Mathlib commit 3ce43c18f614b76e161f911b75a3e1ef641620ff, Lean v4.2.0-rc4).
Two distinct sets are measured in dump_old_names_and_candidates.lean:
1) HF akjadhav/leandojo-lean4-formal-informal-strings-split (hf_names.txt: 47,382 train + 1,344 val + 1,295 test = 50,021 rows; 50,020 distinct names due to 1 duplicate 'aux'; empty informal fields across all rows):
   - 40,149 / 50,021 rows (80.3%) still exist (name only; statements may still differ)
   - 742 / 50,021 rows (1.5%) exist but are deprecated
   - 9,130 / 50,021 rows (9,129 / 50,020 distinct; 18.3%) no longer exist (renamed or removed)
2) Full Oct 2023 LeanDojo Benchmark 4 name list (bm_names.txt) checked against 264,717 public non-deprecated theorems in Mathlib v4.35.0: 80,469 (30.4%) share a name in the full 2023 benchmark; 184,248 (69.6%) are new/unseen.
Source: {REPO_URL}/blob/main/experiments/lean_to_nl_modern_pilot_2026/README.md.""")


def build_slide_08(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _add_chrome(
        s,
        "Historical Stanford CS 197 runs: small-sample category\ntables and one preliminary QLoRA pilot (kept separate)",
        "Computer Science 197 (CS 197) = Stanford research course. Benchmark scores are answer accuracy against a key (no Lean check, no DT).",
        "HISTORICAL",
        "Sources: latex_paper/lean4agi_cs197/; experiments/lean2agi_tmlr_2026/qa.md & mega_prompt.md (commit 0ca10de).",
        "Takeaway: Historical CS 197 studies are small-sample or preliminary and cannot substitute for a controlled scaling experiment."
    )

    # Left card: Writeup A
    _add_rect(s, 0.55, 1.56, 5.95, 4.66, CARD_BG, border=BORDER, border_pt=1.0, rounded=True)
    _add_text(s, 0.78, 1.70, 5.50, 0.34, "Writeup A · In-Repo CS 197 Paper (Jadhav et al.)", size=13.4, bold=True, color=CRIMSON)
    _add_bullets(s, 0.78, 2.12, 5.50, 3.92, [
        ("Authors & path:", "Ameya Jadhav, Shane Mion, Rishi Padmanabhan, Brando Miranda (senior/last) in latex_paper/lean4agi_cs197/."),
        ("Models & corpora:", "Gemma-7B and Mistral-7B fine-tuned on Mistral-7B informalization (250,991 tokens); GPT-3.5 on Claude-3 informalization (101,256 tokens, src/lean4agi/)."),
        ("Evidence status:", "Per-category MATH tables have small category sample sizes (~6 to 26 tasks); downgraded in 2026 review as unreliable."),
        ("Publication target:", "Standalone Stanford Library technical report once finished; NOT merged into the joint TMLR paper."),
    ], size=11.0, space_after=7.0, lead_color=CHARCOAL)

    # Right card: Writeup B
    _add_rect(s, 6.83, 1.56, 5.95, 4.66, CARD_BG, border=BORDER, border_pt=1.0, rounded=True)
    _add_text(s, 7.06, 1.70, 5.50, 0.34, "Writeup B · June 2024 CS 197 Report (Mlauzi et al.)", size=13.4, bold=True, color=CHARCOAL)
    _add_bullets(s, 7.06, 2.12, 5.50, 3.92, [
        ("Authors & data:", "Iddah Mlauzi, Nicolas Reinoza, Irfan Nafi, Vedant Singh (06-14-2024); Llama 3 8B Quantized Low-Rank Adaptation (QLoRA) on public AI4M/leandojo-informalized."),
        ("Hendrycks MATH (prelim.):", "15.2% base  ->  18.3% informalized  vs.  10.4% raw formal traces (benchmark score, single-run preliminary)."),
        ("MMLU College Math:", "38% base  ->  41% informalized  vs.  34% formal (benchmark score, preliminary; MMLU = Massive Multitask Language Understanding)."),
        ("Critical boundary:", "An unrelated collaborator QLoRA pair in private internship logs used a different split and stays withheld; never merge the two."),
    ], size=11.0, space_after=7.0, lead_color=CHARCOAL)

    _set_notes(s, f"""Historical CS 197 Writeups (kept strictly separate).
Writeup A: latex_paper/lean4agi_cs197/ ("Enhancing LLMs for General Reasoning Through Interactive Theorem Prover Integration"). Authors locked 11-27-2026: Ameya Jadhav, Shane Mion, Rishi Padmanabhan, Brando Miranda (senior/last). Models: Gemma-7B, Mistral-7B, GPT-3.5; datasets in src/lean4agi/ (~251k tokens Mistral, ~101k tokens Claude). MATH category differences have 6-26 tasks per category, unreliable.
Writeup B: Drive PDF dated 06-14-2024 (Iddah Mlauzi, Nicolas Reinoza, Irfan Nafi, Vedant Singh). Llama 3 8B with Unsloth QLoRA on public AI4M/leandojo-informalized (DeepSeekMath-7B-Instruct). Authors explicitly call MATH (15.2% -> 18.3% vs 10.4%) and MMLU college math (38% -> 41% vs 34%) preliminary.
Sources: {REPO_URL}/blob/main/experiments/lean2agi_tmlr_2026/qa.md, {REPO_URL}/blob/main/experiments/lean2agi_tmlr_2026/mega_prompt.md.""")


def build_slide_09(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _add_chrome(
        s,
        "Withheld 2024 industry runs and structural confounds\nblock positive causal claims in the public record",
        "All 2024 industry internship scores remain out of this public repository until Soonho Kong and Zhizhen Qin approve release in writing.",
        "WITHHELD & LIMITS",
        "Sources: latex_paper/lean2agi_tmlr_2026/sections/experiments.tex & limitations.tex; experiments/RESULTS.md (commit 0ca10de).",
        "Takeaway: Without a matched no-Lean control, recorded hyperparameters, and corpus filtering, 2024 runs do not isolate a data effect."
    )

    tbl_shape = s.shapes.add_table(5, 2, Inches(0.55), Inches(1.56), Inches(5.75), Inches(2.65))
    _style_table(
        tbl_shape.table,
        [3.65, 2.10],
        ["2024 Industry Evaluation (Held Back)", "Public Release Status"],
        [
            ["Qwen2-1.5B on informalized corpora", "Omitted pending approval"],
            ["Llama 3.1 8B on informalized corpora", "Omitted pending approval"],
            ["Smaller open-weight runs & recipe tests", "Omitted pending approval"],
            ["Proprietary 8B model (two setups)", "Omitted pending approval"],
        ],
        font_size=10.6
    )

    _add_rect(s, 0.55, 4.40, 5.75, 1.84, AMBER_BG, border=AMBER, border_pt=0.9, rounded=True)
    _add_text(s, 0.74, 4.50, 5.37, 0.30, "Release boundary (11-27-2026 lock)", size=12.0, bold=True, color=AMBER)
    _add_bullets(s, 0.74, 4.82, 5.37, 1.32, [
        ("Archive handoff clarified:", "The 11-01-2026 collaborator archive contains tables, plots, and writeups (not a raw training corpus)."),
        ("If approval is declined:", "Withheld tables are dropped permanently rather than paraphrased."),
    ], size=10.5, space_after=4.5, lead_color=AMBER)

    _add_rect(s, 6.55, 1.56, 6.23, 4.68, CARD_BG, border=BORDER, border_pt=1.0, rounded=True)
    _add_text(s, 6.77, 1.70, 5.80, 0.34, "Five structural confounds across the 2024–2026 record", size=12.8, bold=True, color=CHARCOAL)
    _add_bullets(s, 6.77, 2.10, 5.80, 4.02, [
        ("1 · Missing no-Lean & seed controls:", "No 2024 run matched the training recipe without Lean-derived text; no random seed was repeated."),
        ("2 · Unrecorded recipes:", "Learning rates, batch sizes, and epochs for main Qwen2-1.5B and Llama 3.1 8B runs were not preserved."),
        ("3 · Unfiltered training text:", "The round-trip filter has never run on any fine-tuning corpus; 167/200 covers statements in the pilot only."),
        ("4 · Proprietary 8B & terms limits:", "The proprietary 8B evaluation lacked a no-Lean control; 3 Claude-derived corpora need a terms check (banned on Amazon models 01-09-2025)."),
        ("5 · Toolchain mismatch:", "ProofNet compile rates used Lean 4.15, whereas the round-trip fidelity pilot used Mathlib v4.35.0."),
    ], size=10.6, space_after=5.5, lead_color=CRIMSON)

    _set_notes(s, f"""Withheld 2024 Industry Evaluation & Confounds.
Strict privacy boundary: zero AWS internship accuracies, zero standard errors, zero private corpus sizes, and zero internal model codenames.
Private draft headline: fine-tuned models did not establish a consistent gain on natural-language math (GSM8K, MATH, OlympiadBench, Putnam-AXIOM, Putnam-lambda, MMLU subsets), and the proprietary 8B evaluation lacked a control omitting informalized Lean data.
Confounds: missing no-Lean control, single seed, unrecorded hyperparameters, round-trip filter not applied to training data, Claude terms check unresolved, Lean 4.15 vs v4.35.0 mismatch.
Sources: {PAPER_URL}, {REPO_URL}/blob/main/experiments/lean2agi_tmlr_2026/mega_prompt.md.""")


def build_slide_10(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _add_chrome(
        s,
        "Synthesis & next steps: publish honest fidelity bounds,\nsecure clearances, and run one license-clean control",
        "Publication order locked 11-27-2026: Stanford Library technical reports first, then TMLR for the joint paper only.",
        "SYNTHESIS & NEXT STEPS",
        "Sources: latex_paper/lean2agi_tmlr_2026/; experiments/lean2agi_tmlr_2026/qa.md; experiments/pantograph_sft_scaling_2026/ (commit 0ca10de).",
        None
    )

    # Top 2 synthesis cards
    _add_rect(s, 0.55, 1.54, 5.95, 2.02, GREEN_BG, border=GREEN, border_pt=1.0, rounded=True)
    _add_text(s, 0.76, 1.66, 5.55, 0.30, "What the public evidence supports today", size=12.6, bold=True, color=GREEN)
    _add_bullets(s, 0.76, 1.98, 5.55, 1.48, [
        ("Compile ≠ faithful:", "Mismatched ProofNet gold compiles 94.5%; Qwen3-8B hits 0.995 pass@100."),
        ("Round-trip filter works:", "167/200 (83.5% [77.7%, 88.0%]) Mathlib v4.35.0 statements survive."),
        ("Dual LaTeX & PDFs ready:", "latex_paper/lean2agi_tmlr_2026/ compiles TMLR, arXiv, and Stanford Portable Document Format (PDF) drafts."),
    ], size=10.5, space_after=3.5, lead_color=GREEN)

    _add_rect(s, 6.83, 1.54, 5.95, 2.02, AMBER_BG, border=AMBER, border_pt=1.0, rounded=True)
    _add_text(s, 7.04, 1.66, 5.55, 0.30, "What remains open / unverified", size=12.6, bold=True, color=AMBER)
    _add_bullets(s, 7.04, 1.98, 5.55, 1.48, [
        ("Collaborator gates:", "Amazon Web Services (AWS) table clearance (Soonho Kong, Zhizhen Qin) & pending invites (Joseph Rotella, Leonardo de Moura)."),
        ("Proof & human checks:", "Round-trip covers statements only; 167 survivors have no human check yet."),
        ("Downstream gain:", "No controlled run yet; separate Pantograph supervised fine-tuning (SFT) scaling plan has 0 runs."),
    ], size=10.5, space_after=3.5, lead_color=AMBER)

    # 3 numbered next-step cards
    steps = [
        ("1", "Clearances & author locks",
         "Request written AWS table decision (publish vs. drop) and confirm Joseph Rotella, Leonardo de Moura, and Computer Science 197 (CS 197) student roles."),
        ("2", "Stanford Library → TMLR",
         "Polish & deposit standalone CS 197 report (latex_paper/lean4agi_cs197/) and public joint technical report, then submit joint paper to TMLR."),
        ("3", "Post-defense controlled run",
         "On non-Claude AI4M/leandojo-informalized or filtered v4.35.0: base vs. filtered informal vs. matched natural-language math, seeds 42/43/44."),
    ]
    for i, (num, hdr, body) in enumerate(steps):
        nx = 0.55 + i * 4.18
        _add_rect(s, nx, 3.78, 3.86, 2.38, CARD_BG, border=BORDER, border_pt=1.0, rounded=True)
        badge = _add_rect(s, nx + 0.16, 3.94, 0.36, 0.36, CRIMSON, rounded=True)
        tf = badge.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = num
        r.font.name = FONT
        r.font.size = Pt(12.0)
        r.font.bold = True
        r.font.color.rgb = WHITE
        _add_text(s, nx + 0.62, 3.96, 3.08, 0.34, hdr, size=12.6, bold=True, color=CHARCOAL)
        _add_text(s, nx + 0.16, 4.44, 3.54, 1.60, body, size=10.8, color=BODY_TEXT, line_spacing=1.20)

    _add_text(s, 0.55, 6.32, 12.23, 0.42, "Thank you — Questions?   |   github.com/brando90/lean4ai", size=14.5, bold=True, color=CRIMSON, align=PP_ALIGN.CENTER)

    _set_notes(s, f"""Synthesis & Next Steps.
Verified today: compile rates fail as a fidelity signal (94.5% mismatched compile); Lean-checked round-trip filter retains 167/200 (83.5% [77.7%, 88.0%]) modern Mathlib v4.35.0 statements; public modular LaTeX and PDFs committed at 0ca10de.
Open: written AWS table approval; Joseph Rotella and Leonardo de Moura confirmations; CS 197 student authorship decision; human audit and controlled downstream training on license-clean corpora (AI4M/leandojo-informalized or filtered Mathlib v4.35.0, seeds 42/43/44, no-Lean NL math control).
Separate Pantograph SFT scaling study (experiments/pantograph_sft_scaling_2026/) remains unstarted (~318 A100 hours).
Sources: {PAPER_URL}, {REPO_URL}/blob/main/experiments/lean2agi_tmlr_2026/qa.md.""")


def build_slide_11(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _add_chrome(
        s,
        "Backup summary: compile checks miss translation errors;\nround-trip Lean filtering preserves 83.5% of modern statements",
        "Executive takeaways from the public joint Lean-to-natural-language paper (details in BACKUP · 2/5 through BACKUP · 4/5).",
        "BACKUP · 1/5",
        "Sources: latex_paper/lean2agi_tmlr_2026/ (commit 0ca10de); experiments/RESULTS.md. CI = confidence interval; DT = differential testing.",
        "Bottom line: Replace compile-only heuristics with Lean-checked round-trip equivalence and controlled, license-clean ablations."
    )

    cards = [
        ("1 · Headline claim",
         "Public 2024–2026 evidence does not establish that informalized Lean training improves natural-language math; compile checks fail as a fidelity proxy (94.5% mismatched compile, BACKUP · 2/5).",
         CRIMSON),
        ("2 · Mechanism & staleness",
         "Because Lean type-checking accepts unrelated statements and 18.3% of 2023 Hugging Face formal rows (9,129/50,020 distinct names) vanished by Mathlib v4.35.0, legacy dumps add drift and noise (BACKUP · 3/5).",
         CHARCOAL),
        ("3 · Mitigation (round-trip filter)",
         "Supplying compact file context, blindly re-formalizing natural language into Lean 4, and proving definitional or automated equivalence retains 167/200 (83.5%, 95% Wilson CI [77.7%, 88.0%], Lean-checked, no DT; BACKUP · 3/5).",
         GREEN),
        ("4 · Boundary conditions",
         "Round-trip survival is a statement-only automated fidelity proxy (no human audit, proof check, or supervised fine-tuning yet); 2024 Amazon Web Services (AWS) scores remain withheld without no-Lean controls (BACKUP · 4/5).",
         AMBER),
    ]
    for idx, (hdr, body, col) in enumerate(cards):
        r, c = divmod(idx, 2)
        cx = 0.55 + c * 6.23
        cy = 1.56 + r * 2.38
        _add_rect(s, cx, cy, 5.98, 2.18, CARD_BG, border=BORDER, border_pt=1.0, rounded=True)
        _add_rect(s, cx, cy, 0.10, 2.18, col)
        _add_text(s, cx + 0.24, cy + 0.14, 5.56, 0.34, hdr, size=13.4, bold=True, color=col)
        _add_text(s, cx + 0.24, cy + 0.54, 5.56, 1.50, body, size=11.4, color=BODY_TEXT, line_spacing=1.22)

    _set_notes(s, f"""Backup 1/5 — Main Takeaways (standalone executive summary; no raw tables, points to BACKUP 2/5–4/5).
1) Headline claim: 2024 industry runs remain withheld and confounded; compile-only checks accept 94.5% of mismatched ProofNet statements, so compile success is not semantic fidelity (BACKUP 2/5).
2) Mechanism & staleness: 18.3% (9,130/50,021 Hugging Face rows; 9,129/50,020 distinct names) of 2023 LeanDojo theorem names no longer exist in Mathlib v4.35.0, and 69.6% (184,248/264,717) of modern Mathlib theorems are unseen in the full 2023 benchmark list (BACKUP 3/5).
3) Mitigation: Lean-checked round-trip fidelity filter retains 167/200 (83.5%, 95% Wilson CI [77.7%, 88.0%], no DT) as a Lean-checked round-trip survival rate (fidelity proxy pending human audit; see p167 note in BACKUP 3/5).
4) Boundary condition: checks statements only, not proofs; no human audit or controlled downstream training yet; 2024 AWS scores omitted pending approval (BACKUP 4/5).
Sources: {PAPER_URL}, {RESULTS_URL}.""")


def build_slide_12(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _add_chrome(
        s,
        "Result 1: compile pass@100 reaches 0.967–0.995 on ProofNet-v3\nwhile mismatched gold statements compile 94.5% of the time",
        "All numbers Lean-checked with no differential testing (no DT). Higher pass@k = more compiling outputs, NOT translation accuracy.",
        "BACKUP · 2/5",
        "Sources: experiments/qwen3_repro_2026_11_01/README.md; experiments/RESULTS.md; brando90/agi4lean 03_passk_small_models/ (commit 0ca10de).",
        "Bottom line: Syntax/type compilation saturates near 1.0 by k=100 while pass@1 exact match against true gold stays <= 0.3%."
    )

    tbl_shape = s.shapes.add_table(4, 7, Inches(0.55), Inches(1.56), Inches(12.23), Inches(1.90))
    _style_table(
        tbl_shape.table,
        [2.73, 1.35, 1.35, 1.45, 1.45, 1.55, 2.35],
        ["Model (ProofNet-v3 test, 183 tasks)", "pass@1", "pass@5", "pass@10", "pass@50", "pass@100", "Tasks >= 1 pass (gold)"],
        [
            ["Qwen3-1.7B-Base (N=100, Lean 4.15)", "0.156", "0.428", "0.582", "0.891", "0.967", "177/183 (gold 183/183)"],
            ["Qwen3-4B-Base (N=100, Lean 4.15)", "0.234", "0.589", "0.756", "0.977", "0.989", "181/183 (gold 183/183)"],
            ["Qwen3-8B-Base (N=100, Lean 4.15)", "0.186", "0.493", "0.657", "0.941", "0.995", "182/183 (gold 183/183)"],
        ],
        font_size=10.5,
        right_cols={1, 2, 3, 4, 5, 6}
    )

    # Two cards below table
    _add_rect(s, 0.55, 3.68, 5.95, 2.55, CARD_BG, border=BORDER, border_pt=1.0, rounded=True)
    _add_text(s, 0.78, 3.82, 5.50, 0.34, "Negative control: compile ≠ semantic match", size=12.6, bold=True, color=CRIMSON)
    _add_bullets(s, 0.78, 4.20, 5.50, 1.92, [
        ("Mismatched-task ProofNet:", "94.5% of gold statements from a different ProofNet task pass Lean compilation (agi4lean, Lean-checked, no DT)."),
        ("Mismatched-task MiniF2F:", "99.1% pass Lean compilation across wrong tasks."),
        ("Exact match vs. compile:", "pass@1 exact match with the true gold statement is <= 0.3% (reported separately from the 94.5% mismatched-task compile rate)."),
    ], size=10.8, space_after=5.0, lead_color=CHARCOAL)

    _add_rect(s, 6.83, 3.68, 5.95, 2.55, CARD_BG, border=BORDER, border_pt=1.0, rounded=True)
    _add_text(s, 7.06, 3.82, 5.50, 0.34, "Checker audit & uncertainty caveat", size=12.6, bold=True, color=CHARCOAL)
    _add_bullets(s, 7.06, 4.20, 5.50, 1.92, [
        ("Retracted 11-01-2026 run:", "Morning batch mischarged syntax errors across lines; fixed with line-offset tracking, per-candidate namespaces, and #print sentinels."),
        ("One-by-one verification:", "Independent single-file re-checks matched batched verdicts: 1.7B 48/48, 4B 48/48, 8B 78/78."),
        ("Uncertainty disclosure:", "Point estimates reported from unbiased estimator; 95% confidence intervals not yet computed in source record."),
    ], size=10.8, space_after=5.0, lead_color=CHARCOAL)

    _set_notes(s, f"""Backup 2/5 — Core Result 1 (standalone): Compile Success Is Not Semantic Fidelity.
ProofNet-v3 (UDACA/proofnet-v3-lean4, test split, 183 tasks, N=100 samples/task, T=0.7, top_p=0.95, top_k=50, max 512 new tokens, Brain Floating Point 16 [bf16], vLLM 0.21, seed 42, Lean 4.15.0 + Mathlib, no DT).
Gold checker control: 183/183 compile.
Negative control (brando90/agi4lean experiments/03_passk_small_models/): 94.5% of mismatched ProofNet gold statements compile (99.1% on MiniF2F); exact match <= 0.3% at pass@1.
Retracted morning 11-01-2026 batch replaced after fixing batched checker; 1-by-1 re-check matches 48/48 (1.7B), 48/48 (4B), 78/78 (8B).
Sources: {REPO_URL}/blob/main/experiments/qwen3_repro_2026_11_01/README.md, {RESULTS_URL}.""")


def build_slide_13(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _add_chrome(
        s,
        "Result 2: Lean-checked round-trip filtering keeps 167/200 (83.5%)\nmodern Mathlib statements; 18.3% of 2023 names vanished",
        "All checks in Lean / Mathlib v4.35.0 (Lean-checked, no differential testing [no DT]). Survival is an automated fidelity proxy pending human audit.",
        "BACKUP · 3/5",
        "Sources: experiments/lean_to_nl_modern_pilot_2026/README.md; file_context_roundtrip/README.md; RESULTS.md (commit 0ca10de).",
        "Bottom line: File-context informalization + blind Lean equivalence checks yield 83.5% [77.7%, 88.0%] round-trip survival on unseen v4.35.0 theorems."
    )

    tbl1 = s.shapes.add_table(6, 4, Inches(0.55), Inches(1.56), Inches(6.55), Inches(2.65))
    _style_table(
        tbl1.table,
        [2.75, 1.05, 1.05, 1.70],
        ["Round-trip outcome (n=200)", "Count", "Share", "Status / Notes"],
        [
            ["Tier 1: Definitional equality", "116 / 200", "58.0%", "Survives (Lean-checked)"],
            ["Tier 2: aesop / simp_all equiv.", "51 / 200", "25.5%", "Survives (Lean-checked)"],
            ["Equivalence not proved", "29 / 200", "14.5%", "Fails (may be tactic limit)"],
            ["Timeout", "3 / 200", "1.5%", "Fails (automation cap)"],
            ["Did not compile", "1 / 200", "0.5%", "Fails (1 repair allowed)"],
        ],
        font_size=10.0,
        right_cols={1, 2}
    )

    _add_rect(s, 0.55, 4.40, 6.55, 1.84, GREEN_BG, border=GREEN, border_pt=1.0, rounded=True)
    _add_text(s, 0.75, 4.50, 6.15, 0.34, "Combined survival: 167 / 200 = 83.5% [95% Wilson CI: 77.7%, 88.0%]", size=12.4, bold=True, color=GREEN)
    _add_bullets(s, 0.75, 4.86, 6.15, 1.28, [
        ("Scope & test:", "p-val = n/a (CI covers round-trip survival, not certified English fidelity; named predicates like p167 can hide prose errors; CI = confidence interval)."),
        ("Superseded reading:", "Earlier Large Language Model (LLM) reading (196/200 OK) replaced by this Lean check; statements only."),
    ], size=10.3, space_after=4.0, lead_color=CHARCOAL)

    # Right column: Staleness audit table + insight
    tbl2 = s.shapes.add_table(6, 3, Inches(7.35), Inches(1.56), Inches(5.43), Inches(2.65))
    _style_table(
        tbl2.table,
        [2.83, 1.30, 1.30],
        ["Mathlib v4.35.0 Staleness Audit", "Count", "Share"],
        [
            ["2023 HF rows: exist (non-depr.)", "40,149 / 50,021", "80.3%"],
            ["2023 HF rows: deprecated", "742 / 50,021", "1.5%"],
            ["2023 HF rows: renamed/removed", "9,130 / 50,021", "18.3%"],
            ["v4.35.0: in full 2023 benchmark", "80,469 / 264,717", "30.4%"],
            ["v4.35.0: new / unseen theorems", "184,248 / 264,717", "69.6%"],
        ],
        font_size=10.0,
        header_fill=CHARCOAL,
        right_cols={1, 2}
    )

    _add_rect(s, 7.35, 4.40, 5.43, 1.84, CARD_BG, border=BORDER, border_pt=1.0, rounded=True)
    _add_text(s, 7.55, 4.50, 5.05, 0.30, "Sampling & context takeaways", size=12.0, bold=True, color=CHARCOAL)
    _add_bullets(s, 7.55, 4.84, 5.05, 1.30, [
        ("Pre-filtering & HF populations:", "245/299 (81.9%) compiled with sorry; Hugging Face (HF) rows span 50,020 distinct names (9,129 missing), vs. full benchmark name list (80,469/264,717)."),
        ("File context matters:", "Drops uncertainty flags seen when writers only saw isolated declarations (157/200 flagged without context)."),
    ], size=9.9, space_after=4.0, lead_color=CRIMSON)

    _set_notes(s, f"""Backup 3/5 — Core Result 2 (standalone): Lean-Checked Round-Trip Fidelity Filter & Mathlib Staleness.
Round-trip outcome (200 stratified Mathlib v4.35.0 theorems unseen in 2023 benchmark, Lean-checked, no DT):
116 Tier 1 (definitional equality, 58.0%) + 51 Tier 2 (aesop/simp_all, 25.5%) = 167/200 (83.5%, 95% Wilson CI [77.7%, 88.0%], p-val=n/a). Non-surviving: 29 equivalence not proved (14.5%), 3 timeouts (1.5%), 1 compile failure (0.5%). Note (p167, reading): English gloss misstated right-continuity on arbitrary preorders while re-formalization restored IsRightContinuous, so 83.5% [77.7%, 88.0%] is verified round-trip survival (automated fidelity proxy pending human audit).
Staleness audit: 50,021 HF rows (50,020 distinct names; 1 duplicate 'aux') in LeanDojo Benchmark 4 subset (Lean v4.2.0-rc4): 18.3% (9,130 rows / 9,129 distinct) gone, 1.5% (742) deprecated, 80.3% (40,149) exist. Full 2023 benchmark name list vs. 264,717 public non-deprecated theorems in Mathlib v4.35.0: 80,469 (30.4%) overlap, 184,248 (69.6%) unseen.
Sources: {REPO_URL}/blob/main/experiments/lean_to_nl_modern_pilot_2026/README.md, {RESULTS_URL}.""")


def build_slide_14(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _add_chrome(
        s,
        "Result 3 (boundary): CS 197 exploratory runs, withheld 2024 AWS\ntables, and requirements for a controlled study",
        "CS 197 = Stanford Computer Science 197; AWS = Amazon Web Services; no DT = no differential testing. Internal AWS scores omitted.",
        "BACKUP · 4/5",
        "Sources: latex_paper/lean2agi_tmlr_2026/sections/experiments.tex & limitations.tex; experiments/lean2agi_tmlr_2026/qa.md (commit 0ca10de).",
        "Bottom line: Neither historical CS 197 runs nor confounded withheld 2024 evaluations isolate a Lean-to-natural-language benefit."
    )

    tbl = s.shapes.add_table(5, 4, Inches(0.55), Inches(1.56), Inches(12.23), Inches(2.25))
    _style_table(
        tbl.table,
        [3.15, 2.35, 3.25, 3.48],
        ["Study / Cohort", "Corpus & Recipe", "Public Observed Result", "Boundary / Confound"],
        [
            ["CS 197 Writeup A (Jadhav et al.)", "Mistral (251k tokens) / Claude (101k)", "Category MATH tables (in-repo)", "6–26 tasks/category; unreliable"],
            ["CS 197 Writeup B (Mlauzi et al.)", "AI4M/leandojo-informalized, QLoRA", "MATH 15.2%->18.3% vs 10.4% formal (benchmark score)", "Prelim.; MMLU college math 38%->41% vs 34% (benchmark score)"],
            ["2024 AWS open models (withheld)", "Qwen2-1.5B, Llama 3.1 8B, etc.", "Omitted pending written approval", "No no-Lean control; recipes missing"],
            ["2024 Proprietary 8B (withheld)", "Two training setups", "Omitted pending written approval", "No control omitting Lean data"],
        ],
        font_size=10.1
    )

    _add_rect(s, 0.55, 4.02, 5.95, 2.22, AMBER_BG, border=AMBER, border_pt=1.0, rounded=True)
    _add_text(s, 0.76, 4.14, 5.55, 0.32, "Terms & toolchain boundaries", size=12.4, bold=True, color=AMBER)
    _add_bullets(s, 0.76, 4.50, 5.55, 1.66, [
        ("Claude terms constraint:", "3 private corpora used Claude outputs (banned on Amazon models 01-09-2025); terms check needed before release/training."),
        ("Separate projects excluded:", "Unrelated theorem-generation work and the unstarted Pantograph supervised fine-tuning (SFT, 0 runs) study stay outside this report."),
    ], size=10.3, space_after=4.5, lead_color=CHARCOAL)

    _add_rect(s, 6.83, 4.02, 5.95, 2.22, GREEN_BG, border=GREEN, border_pt=1.0, rounded=True)
    _add_text(s, 7.04, 4.14, 5.55, 0.32, "Planned design for next controlled run (not yet run)", size=12.4, bold=True, color=GREEN)
    _add_bullets(s, 7.04, 4.50, 5.55, 1.66, [
        ("Three matched conditions:", "Untouched base vs. round-trip-filtered Lean informalizations vs. matched-size natural-language math control (QLoRA = Quantized Low-Rank Adaptation)."),
        ("Reproducibility pins:", "Public non-Claude corpus (AI4M or Mathlib v4.35.0), recorded hyperparameters, >= 2 seeds (MMLU = Massive Multitask Language Understanding)."),
    ], size=10.2, space_after=4.5, lead_color=CHARCOAL)

    _set_notes(s, f"""Backup 4/5 — Boundary & Controls (standalone).
Clearly separates:
- CS 197 Writeup A (latex_paper/lean4agi_cs197/, Ameya Jadhav, Shane Mion, Rishi Padmanabhan, Brando Miranda last): Gemma-7B, Mistral-7B, GPT-3.5; 250,991 Mistral tokens + 101,256 Claude tokens; small 6-26 task category groups.
- CS 197 Writeup B (06-14-2024 PDF, Iddah Mlauzi, Nicolas Reinoza, Irfan Nafi, Vedant Singh): Llama 3 8B QLoRA on AI4M/leandojo-informalized; MATH 15.2% -> 18.3% (10.4% formal), MMLU college math 38% -> 41% (34% formal), labeled preliminary. Never merge with withheld internship QLoRA numbers.
- 2024 AWS internship evaluations (Qwen2-1.5B, Llama 3.1 8B, InternLM2.5-1.8B, DeepSeek-Coder-7B, proprietary 8B): omitted pending written approval from Soonho Kong and Zhizhen Qin.
Sources: {PAPER_URL}, {REPO_URL}/blob/main/experiments/lean2agi_tmlr_2026/qa.md.""")


def build_slide_15(prs: Presentation) -> None:
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _add_chrome(
        s,
        "Related work & novelty: prior Lean work targets proving;\nwe test NL math transfer and add a Lean-checked fidelity filter",
        "Four literature streams from Section 2 (Related work), verified against references.bib. NL = natural language; SFT = supervised fine-tuning.",
        "BACKUP · 5/5",
        "Sources: latex_paper/lean2agi_tmlr_2026/sections/related_work.tex, introduction.tex, and references.bib (commit 0ca10de). CI = confidence interval; no DT = no differential testing.",
        None
    )

    tbl = s.shapes.add_table(5, 3, Inches(0.55), Inches(1.52), Inches(12.23), Inches(3.72))
    _style_table(
        tbl.table,
        [2.25, 5.28, 4.70],
        ["Stream", "Prior work (verified citations from references.bib)", "What is new in this paper"],
        [
            ["Formal libraries & provers",
             "Lean 4 (de Moura & Ullrich 2021); Mathlib (mathlib Community 2019); LeanDojo (Yang et al. 2023); MiniF2F (Zheng et al. 2022); ProofNet (Azerbayev et al. 2023); PutnamBench (Tsoukalas et al. 2024); Lean Workbook (Ying et al. 2024); DeepSeek-Prover (Xin et al. 2024)",
             "Reverses direction: instead of using NL to help Lean proving, asks whether informalized Lean proofs improve NL math benchmarks"],
            ["NL assisting Lean & autoformalization",
             "Lean-STaR (Lin et al. 2024); Draft, Sketch, and Prove (DSP; Jiang et al. 2023); Autoformalization (Wu et al. 2022); Herald (Gao et al. 2024); data quality & selection (Lu et al. 2024; Chan et al. 2025; Obbad et al. 2024); Back-translation (Sennrich et al. 2016)",
             "Shows compile-only pass@k accepts 94.5% of mismatched ProofNet statements; adds blind re-formalization + Lean equivalence filter"],
            ["NL math pretraining & SFT corpora",
             "OpenWebMath (Paster et al. 2024); Llemma (Azerbayev et al. 2024); DeepSeekMath (Shao et al. 2024); MetaMath (Yu et al. 2024); MAmmoTH (Yue et al. 2024); Textbooks (Gunasekar et al. 2023)",
             "Explains why narrow informalized corpora and unrecorded 2024 recipes prevent isolating data effects without matched no-Lean controls"],
            ["Narrow SFT & low-rank limits",
             "Catastrophic forgetting (Kirkpatrick et al. 2017); Low-Rank Adaptation (LoRA; Hu et al. 2022); Quantized LoRA (QLoRA; Dettmers et al. 2023)",
             "Audits unrecorded 2024 recipes, missing no-Lean controls, and 18.3% Mathlib theorem-name staleness since 2023"],
        ],
        font_size=9.5
    )

    _add_rect(s, 0.55, 5.40, 12.23, 1.42, CRIMSON_BG, border=CRIMSON, border_pt=1.2, rounded=True)
    _add_text(s, 0.76, 5.49, 11.80, 0.28, "Strictly new contributions (Introduction, Section 1)", size=12.0, bold=True, color=CRIMSON)
    _add_text(
        s, 0.76, 5.79, 11.80, 0.96,
        "(1) Honest public separation of verified 2026 Lean-checked measurements from confounded, withheld 2024 evaluations;  "
        "(2) Lean-checked compile-versus-faithful proof that ProofNet compile pass@100 (0.967–0.995) does not measure translation fidelity (94.5% mismatched compile);  "
        "(3) Lean-checked round-trip fidelity filter on 200 modern Mathlib v4.35.0 declarations (167/200 = 83.5%, 95% Wilson CI [77.7%, 88.0%], no DT) plus 2023-vs-v4.35.0 staleness audit.",
        size=10.5, color=CHARCOAL, line_spacing=1.18
    )

    _set_notes(s, f"""Backup 5/5 — Related Work & Novelty (citations verified word-for-word against latex_paper/lean2agi_tmlr_2026/references.bib, commit {COMMIT_SHA}).
Verified bibliography entries cited on slide (ACL = Association for Computational Linguistics; ICLR = International Conference on Learning Representations; NeurIPS = Conference on Neural Information Processing Systems; NeurIPS D&B = NeurIPS Datasets and Benchmarks; NMT = Neural Machine Translation):
- de Moura & Ullrich (2021): The Lean 4 theorem prover and programming language (demoura2021lean4).
- The mathlib Community (2019): The Lean mathematical library, arXiv:1910.09336 (mathlib2020).
- Yang et al. (2023): LeanDojo: Theorem Proving with Retrieval-Augmented Language Models, NeurIPS D&B (yang2023leandojo).
- Zheng et al. (2022): MiniF2F, ICLR (zheng2022minif2f).
- Azerbayev et al. (2023): ProofNet, arXiv:2302.12433 (azerbayev2023proofnet).
- Tsoukalas et al. (2024): PutnamBench, NeurIPS D&B (tsoukalas2024putnambench).
- Ying et al. (2024): Lean Workbook, NeurIPS D&B (ying2024leanworkbook).
- Xin et al. (2024): DeepSeek-Prover, arXiv:2405.14333 (xin2024deepseekprover).
- Lin et al. (2024): Lean-STaR, arXiv:2407.10040 (lin2024leanstar).
- Jiang et al. (2023): Draft, Sketch, and Prove (DSP), ICLR (jiang2023dsp).
- Wu et al. (2022): Autoformalization with Large Language Models, NeurIPS (wu2022autoformalization).
- Gao et al. (2024): Herald, arXiv:2410.10878 (gao2024herald).
- Lu et al. (2024): Process-driven autoformalization (lu2024processdriven).
- Chan et al. (2025): Lean-ing on Quality, arXiv:2502.15795 (chan2025leaning).
- Obbad et al. (2024): ZIP-FIT, arXiv:2410.18194 (obbad2024zipfit).
- Sennrich et al. (2016): Improving NMT Models with Monolingual Data, ACL (sennrich2016backtranslation).
- Paster et al. (2024): OpenWebMath, ICLR (paster2024openwebmath).
- Azerbayev et al. (2024): Llemma, ICLR (azerbayev2024llemma).
- Shao et al. (2024): DeepSeekMath, arXiv:2402.03300 (shao2024deepseekmath).
- Yu et al. (2024): MetaMath, ICLR (yu2024metamath).
- Yue et al. (2024): MAmmoTH, ICLR (yue2024mammoth).
- Gunasekar et al. (2023): Textbooks Are All You Need (gunasekar2023textbooks).
- Kirkpatrick et al. (2017): Overcoming catastrophic forgetting (kirkpatrick2017ewc).
- Hu et al. (2022): LoRA, ICLR (hu2022lora).
- Dettmers et al. (2023): QLoRA, NeurIPS (dettmers2023qlora).
Sources: {REPO_URL}/blob/main/latex_paper/lean2agi_tmlr_2026/sections/related_work.tex, references.bib.""")


BUILDERS = [
    build_slide_01, build_slide_02, build_slide_03,
    build_slide_04, build_slide_05, build_slide_06,
    build_slide_07, build_slide_08, build_slide_09, build_slide_10,
    build_slide_11, build_slide_12, build_slide_13,
    build_slide_14, build_slide_15,
]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--max-slide", type=int, default=len(BUILDERS), help="Build slides 1..N (for batched visual review)")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT, help="Output .pptx path")
    args = ap.parse_args()

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    for fn in BUILDERS[: max(1, min(args.max_slide, len(BUILDERS)))]:
        fn(prs)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(args.out))
    print(f"Wrote {len(prs.slides)} slides to {args.out}")


if __name__ == "__main__":
    main()
