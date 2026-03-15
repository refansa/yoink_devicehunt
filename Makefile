PACKAGE=yoink_devicehunt
AUTHOR="Muhammad Refansa Ali Muzky"

.PHONY: run addlicense addlicense-check

run:
	uv run ./yoink_devicehunt/run_spiders.py

addlicense:
	addlicense -c $(AUTHOR) -f LICENSE -l mit -ignore .venv/** ./yoink_devicehunt

addlicense-check:
	addlicense -c $(AUTHOR) -f LICENSE -l mit -ignore .venv/** -check ./yoink_devicehunt
