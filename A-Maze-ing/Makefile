VENV ?= .venv
PYTHON := $(VENV)/bin/python
FLAKE8 := $(VENV)/bin/flake8
MYPY := $(VENV)/bin/mypy

CONFIG ?= config.txt

.PHONY: all venv install run debug clean lint lint-strict

all: install

venv:
	@if [ ! -x "$(PYTHON)" ]; then python3 -m venv "$(VENV)"; fi

install: venv
	"$(PYTHON)" -m pip install --upgrade pip
	@if [ -f requirements.txt ]; then "$(PYTHON)" -m pip install -r requirements.txt; fi
	"$(PYTHON)" -m pip install flake8 mypy build

run:
	"$(PYTHON)" a_maze_ing.py $(CONFIG)

debug:
	"$(PYTHON)" -m pdb a_maze_ing.py $(CONFIG)

clean:
	rm -rf __pycache__ */__pycache__ .mypy_cache .pytest_cache build dist *.egg-info

lint:
	"$(FLAKE8)" --exclude="$(VENV)" .
	"$(MYPY)" --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs .

lint-strict:
	"$(FLAKE8)" --exclude="$(VENV)" .
	"$(MYPY)" --strict .
