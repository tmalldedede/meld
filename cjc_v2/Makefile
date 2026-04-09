MAIN := meld_cjc_from_dzxb
LEGACY_AUX := \
	$(MAIN).aux \
	$(MAIN).bbl \
	$(MAIN).blg \
	$(MAIN).fdb_latexmk \
	$(MAIN).fls \
	$(MAIN).log \
	$(MAIN).out \
	$(MAIN).synctex.gz

.PHONY: all pdf clean distclean

all: pdf

pdf:
	latexmk

clean:
	latexmk -c
	rm -f $(LEGACY_AUX) missfont.log texput.log build/missfont.log

distclean:
	latexmk -C
	rm -rf build
	rm -f $(LEGACY_AUX) $(MAIN).pdf missfont.log texput.log
