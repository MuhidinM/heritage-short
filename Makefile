# One command: `make film` (or, without make: `python -m pipeline film`).
PY ?= python

.PHONY: setup film radio validate smoke keyframes shots music narration assemble

setup:
	$(PY) -m pip install -r requirements.txt

film:      ; $(PY) -m pipeline film
radio:     ; $(PY) -m pipeline radio
validate:  ; $(PY) -m pipeline validate
smoke:     ; $(PY) -m pipeline smoke
narration: ; $(PY) -m pipeline narration
keyframes: ; $(PY) -m pipeline keyframes
shots:     ; $(PY) -m pipeline shots
music:     ; $(PY) -m pipeline music
assemble:  ; $(PY) -m pipeline assemble
