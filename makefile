.ONESHELL:

# **************************************************************************** #
#								VENV / VARIABLES                               #
# **************************************************************************** #

VENV_DIR = .venv
PYTHON = $(VENV_DIR)/bin/python3

# **************************************************************************** #
#								RULES                                          #
# **************************************************************************** #

install: $(VENV_DIR)

$(VENV_DIR): pyproject.toml
	@UV_PROJECT_ENVIRONMENT=$(VENV_DIR) uv sync

run: $(VENV_DIR)
	@$(PYTHON) pac-man.py config.json

lint: $(VENV_DIR)
	@printf "Testing with flake8...\n"
	$(PYTHON) -m flake8
	@printf "\nTesting with mypy...\n"
	$(PYTHON) -m mypy --warn-return-any --warn-unused-ignores \
		--ignore-missing-imports --disallow-untyped-defs \
		--check-untyped-defs

clean:
	@rm -rf __pycache__
	@rm -rf */__pycache__
	@rm -rf */*/__pycache__

fclean: clean
	@rm -rf $(VENV_DIR)

.PHONY: install run lint clean fclean