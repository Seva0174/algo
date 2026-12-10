# Commandes du projet (à lancer depuis la racine du dépôt).
# Elles suivent les sous-sections de l'annexe B du rapport, « Installation et exécution ».
#
#   make            : affiche cette aide
#   make test       : lance les 36 tests unitaires
#   make list       : affiche les algorithmes et les instances disponibles
#   make exemple    : résout STS9 avec le glouton et affiche la solution
#   make solve ALGO=bnb INST=E.1 [LIMITE=120] [GRAINE=0]
#                   : lance un algorithme au choix sur une instance au choix
#   make analyse    : refait tableaux et graphiques à partir des CSV fournis (quelques secondes)
#   make reglage    : refait le tableau de réglage du glouton aléatoire (environ 15 s)
#   make campagne   : relance toute la campagne puis l'analyse (environ 1 h 20 sur 5 cœurs)
#
# Réservé au groupe (les sources LaTeX ne sont pas dans l'archive rendue, seul le PDF y est) :
#   make report     : compile rapport/rapport.tex en rapport/rapport.pdf
#   make archive    : compile le rapport puis crée l'archive à déposer sur Moodle
#                     (MinSetCover_<noms>.tar.gz, avec rapport.pdf à la racine)
#   make clean      : supprime les fichiers produits par la compilation et l'archive

PYTHON = python3
FINAL = experiments/final
RAPPORT = rapport
ARCHIVE = MinSetCover_CINQUE_MEHENNI_BENKACEM_NAKAI_TAN

# Valeurs par défaut de « make solve », à changer sur la ligne de commande.
ALGO = greedy
INST = STS9
LIMITE = 120
GRAINE = 0

.PHONY: aide test list exemple solve analyse reglage campagne report archive clean

aide:
	@sed -n '1,19p' Makefile

test:
	$(PYTHON) -m unittest discover -s tests

list:
	$(PYTHON) -m setcover list

exemple:
	$(PYTHON) -m setcover solve -a greedy STS9 --show

solve:
	$(PYTHON) -m setcover solve -a $(ALGO) $(INST) -t $(LIMITE) --seed $(GRAINE) --show

analyse:
	$(PYTHON) $(FINAL)/analyze.py

reglage:
	$(PYTHON) $(FINAL)/tune_greedy_random.py

campagne:
	sh $(FINAL)/run.sh
	$(PYTHON) $(FINAL)/analyze.py

report:
	cd $(RAPPORT) && latexmk -pdf -interaction=nonstopmode rapport.tex

# L'archive contient le code, les instances, la campagne et ses CSV, la documentation
# et le rapport en PDF. Elle ne contient pas : les anciennes campagnes (raw_old_*), les
# caches Python, results/ (essais personnels), l'environnement Manim et les fichiers
# de travail du groupe (CLAUDE.md, PLAN.md, TACHE.md...).
archive: report
	rm -rf build/$(ARCHIVE) $(ARCHIVE).tar.gz
	mkdir -p build/$(ARCHIVE)
	cp -r setcover tests USPC-instances generated experiments doc build/$(ARCHIVE)/
	cp README.md DOCUMENTATION.md Makefile build/$(ARCHIVE)/
	cp $(RAPPORT)/rapport.pdf build/$(ARCHIVE)/rapport.pdf
	rm -rf build/$(ARCHIVE)/experiments/final/raw_old_*
	find build/$(ARCHIVE) -name __pycache__ -prune -exec rm -rf {} +
	cd build && tar czf ../$(ARCHIVE).tar.gz $(ARCHIVE)
	rm -rf build
	@echo "Archive créée : $(ARCHIVE).tar.gz"

clean:
	cd $(RAPPORT) && latexmk -C rapport.tex
	rm -f $(RAPPORT)/rapport.bbl $(RAPPORT)/rapport.run.xml $(RAPPORT)/*.synctex.gz
	rm -rf build $(ARCHIVE).tar.gz
