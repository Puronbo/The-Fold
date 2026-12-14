# The Fold: every step the corpus needs, with no hidden state.
#
#   make            list the targets
#   make all        gates, axiom census, tests, site
#   make site       build the static site into site/
#   make serve      serve site/ on http://localhost:8000
#
# Needs python3. `make build` and `make audit` also need `lake` on PATH.

.DEFAULT_GOAL := help
PYTHON ?= python3
PORT ?= 8000

.PHONY: help all build check audit ml test site site-check serve pdf clean

help:
	@echo "make build       compile the Lean library (lake build)"
	@echo "make check       the corpus gates (check.py)"
	@echo "make audit       the axiom census over every theorem (proof_audit.py)"
	@echo "make ml          the machine learning report (ml/fold_ml.py)"
	@echo "make test        every test in tests/"
	@echo "make site        build the static site into site/"
	@echo "make site-check  fail if site/ is out of date"
	@echo "make serve       serve site/ on port $(PORT)"
	@echo "make pdf         typeset the paper (pdflatex, two passes)"
	@echo "make all         build, check, audit, test, site"
	@echo "make clean       remove site/ and the Lean build directory"

all: build check audit test site

build:
	lake build

check:
	$(PYTHON) check.py

audit:
	$(PYTHON) proof_audit.py

ml:
	$(PYTHON) -m ml.fold_ml

test:
	$(PYTHON) -m unittest discover -s tests

site:
	$(PYTHON) tools/build_site.py

site-check:
	$(PYTHON) tools/build_site.py --check

serve: site
	$(PYTHON) -m http.server $(PORT) --directory site

pdf:
	pdflatex the-fold.tex
	pdflatex the-fold.tex

clean:
	rm -rf site .lake
