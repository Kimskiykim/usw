"""Локальная имитация публикации без внешних команд."""
import sys
from pathlib import Path


if __name__ == "__main__":
    with Path(__file__).with_name("publications.log").open("a", encoding="utf-8", newline="\n") as log:
        log.write(" ".join(sys.argv[1:]) + "\n")
