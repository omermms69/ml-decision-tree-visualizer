"""Karar agacini JSON formatina serialize et"""


def serialize_tree(tree_node):
    """TreeNode'u JSON serilestirilebilir dict'e donustur"""
    if tree_node is None:
        return None
    return tree_node.to_dict()


def serialize_steps(step_tracker):
    """StepTracker'i JSON formatina donustur"""
    if step_tracker is None:
        return {'total_steps': 0, 'steps': []}
    return step_tracker.to_dict()


def calculate_tree_metrics(tree_node, test_data=None, target_attribute=None):
    """Agac metrikleri hesapla"""
    metrics = {
        'tree_depth': _get_depth(tree_node),
        'leaf_count': _count_leaves(tree_node),
        'node_count': _count_nodes(tree_node),
        'average_depth': _calculate_average_depth(tree_node)
    }

    if test_data is not None and target_attribute is not None:
        metrics['test_accuracy'] = None

    return metrics


def _get_depth(node):
    """Agac derinligini hesapla"""
    if node is None or node.is_leaf:
        return node.depth if node else 0

    max_depth = node.depth
    for child in node.branches.values():
        child_depth = _get_depth(child)
        max_depth = max(max_depth, child_depth)

    return max_depth


def _count_leaves(node):
    """Yaprak sayisini hesapla"""
    if node is None:
        return 0

    if node.is_leaf:
        return 1

    count = 0
    for child in node.branches.values():
        count += _count_leaves(child)

    return count


def _count_nodes(node):
    """Toplam dugum sayisini hesapla"""
    if node is None:
        return 0

    count = 1
    for child in node.branches.values():
        count += _count_nodes(child)

    return count


def _calculate_average_depth(node):
    """Ortalama yaprak derinligini hesapla"""
    depths = []
    _collect_leaf_depths(node, depths)

    if not depths:
        return 0

    return sum(depths) / len(depths)


def _collect_leaf_depths(node, depths):
    """Yaprak derinliklerini topla"""
    if node is None:
        return

    if node.is_leaf:
        depths.append(node.depth)
    else:
        for child in node.branches.values():
            _collect_leaf_depths(child, depths)
