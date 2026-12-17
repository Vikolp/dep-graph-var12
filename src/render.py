"""Текстовые и графические представления одного графа."""
import os
import webbrowser
from pathlib import Path


def plantuml(graph):
    """Использовать псевдонимы для имён со специальными символами."""
    ids = {name: f"p{i}" for i, name in enumerate(graph)}
    lines = ["@startuml", "left to right direction"]
    lines.extend(f'rectangle "{n}" as {key}' for n, key in ids.items())
    for name, children in graph.items():
        lines.extend(f"{ids[name]} --> {ids[c]}" for c in children)
    return "\n".join([*lines, "@enduml", ""])


def tree(graph):
    """Раскрыть каждый узел один раз у первого родителя BFS."""
    root = next(iter(graph))
    parents = {root: None}
    for name, children in graph.items():
        for child in children:
            parents.setdefault(child, name)

    def visit(name, prefix, path):
        for i, child in enumerate(graph[name]):
            last = i == len(graph[name]) - 1
            label = prefix + ("\\-- " if last else "|-- ") + child
            if child in path:
                print(label, "[цикл]")
            elif parents[child] != name:
                print(label, "[повтор]")
            else:
                print(label)
                visit(child, prefix + ("    " if last else "|   "),
                      path | {child})

    print(root)
    visit(root, "", {root})


def layout(graph, width):
    """Разместить уровни BFS в колонках."""
    levels = {next(iter(graph)): 0}
    columns = {}
    for name, children in graph.items():
        level = levels[name]
        columns.setdefault(level, []).append(name)
        for child in children:
            levels.setdefault(child, level + 1)
    height = max(map(len, columns.values())) * 80 + 60
    points = {}
    for level, names in columns.items():
        top = (height - (len(names) - 1) * 80) // 2
        for row, name in enumerate(names):
            points[name] = (40 + level * (width + 110), top + row * 80)
    return points, height


def edge(start, end, width):
    """Обвести обратную связь дугой над узлами."""
    x, y = start
    u, v = end
    if u > x:
        path = f"M{x+width} {y} L{u-5} {v}"
    elif u == x:
        path = (f"M{x} {y} C{x-45} {y-42} {u-45} {v+42} {u-5} {v}")
    else:
        path = (f"M{x+width//2} {y-20} "
                f"C{x} {y-65} {u+width} {v-65} {u+width//2} {v-25}")
    return f'<path d="{path}" marker-end="url(#arrow)"/>'


def svg(graph):
    """Создать автономное изображение для браузера."""
    width = max(120, max(map(len, graph)) * 10 + 32)
    points, height = layout(graph, width)
    size = max(x for x, y in points.values()) + width + 50
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" '
        f'height="{height}" viewBox="0 0 {size} {height}">',
        '<title>Граф зависимостей</title>',
        '<rect width="100%" height="100%" fill="#f3f7fc"/>',
        '<marker id="arrow" markerWidth="7" markerHeight="7" '
        'refX="6" refY="3" orient="auto">',
        '<path d="M0 0L6 3L0 6Z" fill="#507190"/></marker>',
        '<g stroke="#507190" stroke-width="2" fill="none">',
    ]
    for name, children in graph.items():
        lines.extend(edge(points[name], points[c], width) for c in children)
    lines.append('</g><g font-family="monospace" text-anchor="middle">')
    root = next(iter(graph))
    for name, (x, y) in points.items():
        color = "#143555" if name == root else "#006b65"
        lines.append(f'<rect x="{x}" y="{y-20}" width="{width}" '
                     f'height="40" rx="9" fill="{color}"/>')
        lines.append(f'<text x="{x+width//2}" y="{y+5}" fill="white" '
                     f'font-size="15">{name}</text>')
    return "\n".join([*lines, "</g></svg>"])


def display(graph, args):
    """Сохранить обе схемы и при необходимости открыть изображение."""
    if args.ascii:
        tree(graph)
    folder = Path("out")
    folder.mkdir(exist_ok=True)
    name = "graph-" + args.package + ("-reverse" if args.reverse else "")
    for suffix, render in ((".puml", plantuml), (".svg", svg)):
        file = folder / (name + suffix)
        file.write_text(render(graph), encoding="utf-8")
        print("Сохранено", file)
    if args.no_open:
        return
    if os.name == "nt":
        os.startfile(str(file.resolve()))
    elif not webbrowser.open(file.resolve().as_uri()):
        print("Откройте SVG в браузере вручную")
