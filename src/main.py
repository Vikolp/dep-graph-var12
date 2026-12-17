"""Командная строка анализатора."""
import lzma
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

from .cli import parser_for
from .graph import bfs, local, reverse
from .render import display
from .repository import ubuntu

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
    parser = parser_for(INDEX + "Packages.xz")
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
            if isinstance(value, bool):
                value = "да" if value else "нет"
            print(f"--{key.replace('_', '-')}={value}")
        return
    graph = local(args) if args.test else ubuntu(args)
    if args.reverse:
        graph = reverse(graph)
    if args.direct:
        print("\n".join(graph[args.package]) or "Нет зависимостей")
        return
    result = bfs(graph, args.package, args.depth)
    display(result, args)


def main():
    """Сообщить об ошибках загрузки и формата."""
    try:
        run(options())
    except FileNotFoundError:
        sys.exit("Файл не найден. Для загрузки уберите --offline")
    except (OSError, EOFError, lzma.LZMAError):
        sys.exit("Ошибка загрузки или чтения. Проверьте сеть и файлы")
    except (ValueError, KeyError) as exc:
        if not re.search("[А-Яа-я]", str(exc)):
            sys.exit("Ошибка формата данных репозитория")
        sys.exit(f"Ошибка: {exc}")


if __name__ == "__main__":
    main()
