"""Командная строка анализатора."""
import argparse
import re
import sys
import lzma

from .repository import ubuntu
from .graph import bfs, local, reverse
from pathlib import Path
from urllib.parse import urlsplit

INDEX = "https://archive.ubuntu.com/ubuntu/dists/noble/main/binary-amd64/"
MAX_DEPTH = 500


def validate_source(args):
    """Проверить источник с учётом режима."""
    if args.test:
        if not Path(args.repo).is_file():
            raise ValueError("Укажите файл тестового графа через --repo")
        return
    url = urlsplit(args.repo)
    if url.scheme not in ("http", "https") or not url.hostname:
        raise ValueError("--repo требует URL HTTP(S)")
    if url.port == 0 or re.search(r"\s", args.repo):
        raise ValueError("Некорректный адрес --repo")


def options(argv=None):
    """Разобрать параметры и проверить их совместимость."""
    parser = argparse.ArgumentParser(description="Граф зависимостей Ubuntu")
    parser.add_argument("--package", required=True, help="имя пакета")
    parser.add_argument("--repo", default=INDEX + "Packages.xz")
    parser.add_argument("--test", action="store_true", help="локальный JSON")
    parser.add_argument("--version", required=True, help="точная версия")
    parser.add_argument("--ascii", action="store_true", help="ASCII-дерево")
    parser.add_argument("--depth", type=int, default=2, help="глубина BFS")
    parser.add_argument("--config", action="store_true")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--direct", action="store_true")
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args(argv)
    pattern = r"[A-Z]+" if args.test else r"[a-z0-9][a-z0-9+.-]+"
    if not re.fullmatch(pattern, args.package):
        parser.error("Неверное имя --package для выбранного режима")
    if not re.fullmatch(r"(?:\d+:)?[0-9][A-Za-z0-9.+~:-]*", args.version):
        parser.error("Неверная версия --version")
    if not 0 <= args.depth <= MAX_DEPTH:
        parser.error(f"--depth должен быть от 0 до {MAX_DEPTH}")
    try:
        validate_source(args)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    return args


def run(args):
    """Вывести конфигурацию или зависимости."""
    if args.config:
        for key, value in vars(args).items():
            print(f"{key}={value}")
        return
    graph = local(args) if args.test else ubuntu(args)
    if args.reverse:
        graph = reverse(graph)
    if args.direct:
        print("\n".join(graph[args.package]) or "Нет зависимостей")
        return
    result = bfs(graph, args.package, args.depth)
    for name, children in result.items():
        print(name, "->", ", ".join(children) or "-")


def main():
    """Сообщить об ошибках загрузки и формата."""
    try:
        run(options())
    except (OSError, ValueError, KeyError, EOFError, lzma.LZMAError) as exc:
        sys.exit(f"Ошибка: {exc}")


if __name__ == "__main__":
    main()
