"""Операции с ориентированным графом."""
import json
import re
from pathlib import Path


def local(args):
    """Проверить список смежности тестовой версии 1."""
    graph = json.loads(Path(args.repo).read_text(encoding="utf-8-sig"))
    if not isinstance(graph, dict) or args.version != "1":
        raise ValueError("Нужен JSON-объект и тестовая версия 1")
    for name, children in graph.items():
        if not re.fullmatch("[A-Z]+", name) or not isinstance(children, list):
            raise ValueError("Нужны заглавные латинские имена и списки")
        if any(not isinstance(c, str) or c not in graph for c in children):
            raise ValueError(f"Неизвестная зависимость у {name}")
        graph[name] = list(dict.fromkeys(children))
    if args.package not in graph:
        raise ValueError("Нет такого пакета в тестовом файле")
    return graph


def bfs(graph, root, depth):
    """Рекурсивно обойти уровни, сохраняя рёбра к посещённым узлам."""
    result = {root: []}

    def visit(level, remaining):
        if not remaining or not level:
            return
        following = []
        for name in level:
            result[name] = graph.get(name, [])
            for child in result[name]:
                if child not in result:
                    result[child] = []
                    following.append(child)
        visit(following, remaining - 1)

    visit([root], depth)
    return result


def reverse(graph):
    """Направить связи от зависимости к использующим её пакетам."""
    parents = {name: [] for name in graph}
    for name, children in graph.items():
        for child in children:
            parents.setdefault(child, []).append(name)
    return parents
