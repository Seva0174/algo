# Rapport LaTeX (dossier rapport/)
#   make report : compile rapport/main.tex en rapport/main.pdf
#   make clean  : supprime les fichiers produits par la compilation (PDF compris)

RAPPORT = rapport

.PHONY: report clean

report:
	cd $(RAPPORT) && latexmk -pdf -interaction=nonstopmode main.tex

clean:
	cd $(RAPPORT) && latexmk -C main.tex
	rm -f $(RAPPORT)/main.bbl $(RAPPORT)/main.run.xml $(RAPPORT)/*.synctex.gz
