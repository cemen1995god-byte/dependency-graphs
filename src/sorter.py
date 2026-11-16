"""Модуль топологической сортировки графа."""

from typing import Dict, List, Tuple
from src.graph import DependencyGraph


def _build_adjacency(
    graph: DependencyGraph,
) -> Tuple[Dict[str, int], Dict[str, List[str]]]:
    """Строит списки смежности и in-degree.
    Args:
        graph: Граф зависимостей.
    Returns:
        Кортеж (in_degree, adj_list).
    """
    in_degree: Dict[str, int] = {
        node: 0 for node in graph.nodes
    }
    adj_list: Dict[str, List[str]] = {
        node: [] for node in graph.nodes
    }
    for parent, child in graph.edges:
        if parent in in_degree and child in in_degree:
            in_degree[parent] += 1
            adj_list[child].append(parent)
    return in_degree, adj_list


def _kahn_traverse(
    in_degree: Dict[str, int],
    adj_list: Dict[str, List[str]],
) -> List[str]:
    """Выполняет обход по алгоритму Кана.
    Args:
        in_degree: Словарь in-degree.
        adj_list: Списки смежности.
    Returns:
        Список узлов в топологическом порядке.
    """
    queue: List[str] = [
        node for node, degree in in_degree.items()
        if degree == 0
    ]
    order: List[str] = []
    while queue:
        current = queue.pop(0)
        order.append(current)
        for neighbor in adj_list[current]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)
    return order


def _find_cyclic(
    graph: DependencyGraph,
    order: List[str],
) -> List[str]:
    """Находит узлы, попавшие в цикл.
    Args:
        graph: Исходный граф.
        order: Топологический порядок.
    Returns:
        Список узлов, не вошедших в порядок.
    """
    ordered_set = set(order)
    return [
        node for node in sorted(graph.nodes)
        if node not in ordered_set
    ]


def topological_sort(
    graph: DependencyGraph,
) -> Tuple[List[str], List[str]]:
    """Топологическая сортировка алгоритмом Кана.
    Args:
        graph: Построенный граф зависимостей.
    Returns:
        Кортеж (порядок_загрузки, узлы_в_цикле).
    """
    in_degree, adj_list = _build_adjacency(graph)
    order = _kahn_traverse(in_degree, adj_list)
    cyclic = _find_cyclic(graph, order)
    return order, cyclic
