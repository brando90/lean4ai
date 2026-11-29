STANFORD=main
TMLR=00_main_tmlr_2026
ARXIV=00_main_arxiv
PDFLATEX?=pdflatex
BIBTEX?=bibtex

.PHONY: all stanford tmlr arxiv check clean

all: stanford tmlr arxiv

stanford:
	mkdir -p _build
	$(PDFLATEX) -interaction=nonstopmode -halt-on-error -output-directory=_build $(STANFORD).tex
	BIBINPUTS=.: BSTINPUTS=.: $(BIBTEX) _build/$(STANFORD)
	$(PDFLATEX) -interaction=nonstopmode -halt-on-error -output-directory=_build $(STANFORD).tex
	$(PDFLATEX) -interaction=nonstopmode -halt-on-error -output-directory=_build $(STANFORD).tex
	cp _build/$(STANFORD).pdf .

tmlr:
	mkdir -p _build
	$(PDFLATEX) -interaction=nonstopmode -halt-on-error -output-directory=_build $(TMLR).tex
	BIBINPUTS=.: BSTINPUTS=.: $(BIBTEX) _build/$(TMLR)
	$(PDFLATEX) -interaction=nonstopmode -halt-on-error -output-directory=_build $(TMLR).tex
	$(PDFLATEX) -interaction=nonstopmode -halt-on-error -output-directory=_build $(TMLR).tex
	cp _build/$(TMLR).pdf .

arxiv:
	mkdir -p _build
	$(PDFLATEX) -interaction=nonstopmode -halt-on-error -output-directory=_build $(ARXIV).tex
	BIBINPUTS=.: BSTINPUTS=.: $(BIBTEX) _build/$(ARXIV)
	$(PDFLATEX) -interaction=nonstopmode -halt-on-error -output-directory=_build $(ARXIV).tex
	$(PDFLATEX) -interaction=nonstopmode -halt-on-error -output-directory=_build $(ARXIV).tex
	cp _build/$(ARXIV).pdf .

check:
	python3 ~/agents-config/scripts/latex_sentence_lines.py --check sections/*.tex

clean:
	rm -rf _build
