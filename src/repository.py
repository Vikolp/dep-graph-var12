"""Чтение индекса Ubuntu без APT."""
import gzip
import hashlib
import lzma
import re
from pathlib import Path
from urllib.request import urlopen


def download(url, offline):
    """Хранить последнюю копию каждого индекса для автономного запуска."""
    cache = Path(".cache") / hashlib.sha256(url.encode()).hexdigest()
    if offline:
        return cache.read_bytes()
    with urlopen(url, timeout=30) as response:
        data = response.read()
    cache.parent.mkdir(exist_ok=True)
    cache.write_bytes(data)
    return data


def records(data):
    """Разобрать абзацы Packages и продолжения полей."""
    if data.startswith(b"\xfd7zXZ"):
        data = lzma.decompress(data)
    elif data.startswith(b"\x1f\x8b"):
        data = gzip.decompress(data)
    source = data.decode().replace("\r\n", "\n")
    for block in source.strip().split("\n\n"):
        fields = {}
        key = ""
        for line in block.splitlines():
            if line.startswith((" ", "\t")):
                fields[key] += " " + line.strip()
            else:
                key, value = line.split(":", 1)
                fields[key] = value.strip()
        yield fields


def dependencies(fields):
    """Получить все варианты обязательных связей в исходном порядке."""
    names = {}
    for key in ("Pre-Depends", "Depends"):
        for part in re.split(r"[,|]", fields.get(key, "")):
            match = re.match(r"\s*([a-z0-9][a-z0-9+.-]*)", part)
            if match:
                names[match[1]] = None
    return list(names)


def ubuntu(args):
    """Выбрать версию корня и первые записи остальных пакетов."""
    graph = {}
    data = download(args.repo, args.offline)
    for fields in records(data):
        name = fields["Package"]
        if not re.fullmatch(r"[a-z0-9][a-z0-9+.-]*", name):
            raise ValueError("Недопустимое имя пакета в индексе")
        if name == args.package and fields["Version"] != args.version:
            continue
        graph.setdefault(name, dependencies(fields))
    if args.package not in graph:
        raise ValueError("Пакет с указанной версией не найден")
    return graph
