"""
C4.5 Algoritmasi
Gain Ratio kullanir, surekli oznitelikleri isleyebilir
"""
import pandas as pd
import numpy as np
from backend.models.tree_node import TreeNode
from backend.models.step_tracker import StepTracker
from backend.algorithms.metrics import (
    calculate_entropy,
    calculate_gain_ratio,
    calculate_class_distribution,
    is_continuous,
    find_best_threshold
)


class C45:
    """C4.5 Karar Agaci Algoritmasi"""

    def __init__(self, max_depth=10, min_samples_split=2, step_tracker=None):
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.step_tracker = step_tracker if step_tracker is not None else StepTracker()
        self.tree = None
        self.target_attribute = None
        self.feature_attributes = None
        self.continuous_attributes = {}

    def fit(self, data, target_attribute, feature_attributes=None):
        """Karar agacini egit"""
        self.target_attribute = target_attribute

        if feature_attributes is None:
            self.feature_attributes = [col for col in data.columns if col != target_attribute]
        else:
            self.feature_attributes = feature_attributes

        # Identify continuous attributes
        for attr in self.feature_attributes:
            self.continuous_attributes[attr] = is_continuous(data[attr])

        continuous_count = sum(self.continuous_attributes.values())

        self.step_tracker.add_step(
            action='start_algorithm',
            description=f'C4.5 started. Dataset: {len(data)} samples, {len(self.feature_attributes)} features',
            data={
                'total_samples': len(data),
                'features': self.feature_attributes,
                'target': target_attribute,
                'continuous_features': [k for k, v in self.continuous_attributes.items() if v],
                'discrete_features': [k for k, v in self.continuous_attributes.items() if not v]
            }
        )

        initial_entropy = calculate_entropy(data[target_attribute])
        class_dist = calculate_class_distribution(data[target_attribute])

        self.step_tracker.add_step(
            action='calculate_root_entropy',
            description=f'Root entropy: {initial_entropy:.4f}',
            data={
                'entropy': initial_entropy,
                'class_distribution': class_dist,
                'samples': len(data)
            }
        )

        self.tree = self._build_tree(
            data=data,
            attributes=self.feature_attributes.copy(),
            depth=0,
            parent_description='root'
        )

        self.step_tracker.add_step(
            action='finish_algorithm',
            description=f'C4.5 completed. Total {len(self.step_tracker)} steps',
            data={
                'tree_depth': self._calculate_tree_depth(self.tree),
                'leaf_count': self._count_leaves(self.tree)
            }
        )

        return self.tree

    def _build_tree(self, data, attributes, depth, parent_description):
        """Recursive tree building"""
        node = TreeNode()
        node.depth = depth
        node.sample_count = len(data)
        node.class_distribution = calculate_class_distribution(data[self.target_attribute])
        node.entropy = calculate_entropy(data[self.target_attribute])

        # Stop conditions (same as ID3)
        if len(data[self.target_attribute].unique()) == 1:
            node.is_leaf = True
            node.prediction = data[self.target_attribute].iloc[0]
            self.step_tracker.add_step(
                action='create_leaf_pure',
                description=f'{parent_description} -> Leaf (pure): {node.prediction}',
                data={'depth': depth, 'prediction': node.prediction, 'samples': node.sample_count, 'reason': 'pure_node'}
            )
            return node

        if len(attributes) == 0:
            node.is_leaf = True
            node.prediction = data[self.target_attribute].mode()[0]
            self.step_tracker.add_step(
                action='create_leaf_no_attributes',
                description=f'{parent_description} -> Leaf (no attrs): {node.prediction}',
                data={'depth': depth, 'prediction': node.prediction, 'samples': node.sample_count, 'reason': 'no_attributes'}
            )
            return node

        if depth >= self.max_depth:
            node.is_leaf = True
            node.prediction = data[self.target_attribute].mode()[0]
            self.step_tracker.add_step(
                action='create_leaf_max_depth',
                description=f'{parent_description} -> Leaf (max depth): {node.prediction}',
                data={'depth': depth, 'prediction': node.prediction, 'samples': node.sample_count, 'reason': 'max_depth_reached'}
            )
            return node

        if node.sample_count < self.min_samples_split:
            node.is_leaf = True
            node.prediction = data[self.target_attribute].mode()[0]
            self.step_tracker.add_step(
                action='create_leaf_min_samples',
                description=f'{parent_description} -> Leaf (min samples): {node.prediction}',
                data={'depth': depth, 'prediction': node.prediction, 'samples': node.sample_count, 'reason': 'min_samples'}
            )
            return node

        # Calculate Gain Ratio for each attribute
        gain_ratios = {}
        thresholds = {}

        for attr in attributes:
            if self.continuous_attributes.get(attr, False):
                best_threshold, best_gr = find_best_threshold(data, attr, self.target_attribute)
                if best_threshold is not None:
                    gain_ratios[attr] = best_gr
                    thresholds[attr] = best_threshold
            else:
                gr = calculate_gain_ratio(data, attr, self.target_attribute)
                gain_ratios[attr] = gr

        if not gain_ratios:
            node.is_leaf = True
            node.prediction = data[self.target_attribute].mode()[0]
            return node

        self.step_tracker.add_step(
            action='calculate_gain_ratios',
            description=f'Depth {depth}: Gain Ratio calculated',
            data={
                'depth': depth,
                'gain_ratios': {k: round(v, 4) for k, v in gain_ratios.items()},
                'thresholds': {k: round(v, 4) for k, v in thresholds.items()},
                'entropy': round(calculate_entropy(data[self.target_attribute]), 4),
                'samples': node.sample_count
            }
        )

        # Select best attribute
        best_attribute = max(gain_ratios, key=gain_ratios.get)
        node.attribute = best_attribute
        node.gain_ratio = gain_ratios[best_attribute]

        if best_attribute in thresholds:
            node.threshold = thresholds[best_attribute]

            self.step_tracker.add_step(
                action='select_best_attribute_continuous',
                description=f'{parent_description} -> Selected: "{best_attribute}" <= {node.threshold:.4f} (GR: {node.gain_ratio:.4f})',
                data={
                    'depth': depth,
                    'best_attribute': best_attribute,
                    'threshold': node.threshold,
                    'gain_ratio': node.gain_ratio,
                    'gain_ratios': {k: round(v, 4) for k, v in gain_ratios.items()},
                    'samples': node.sample_count,
                    'type': 'continuous'
                }
            )
        else:
            self.step_tracker.add_step(
                action='select_best_attribute_discrete',
                description=f'{parent_description} -> Selected: "{best_attribute}" (GR: {node.gain_ratio:.4f})',
                data={
                    'depth': depth,
                    'best_attribute': best_attribute,
                    'gain_ratio': node.gain_ratio,
                    'gain_ratios': {k: round(v, 4) for k, v in gain_ratios.items()},
                    'samples': node.sample_count,
                    'type': 'discrete'
                }
            )

        # Remaining attributes
        if best_attribute in thresholds:
            remaining_attributes = attributes.copy()
        else:
            remaining_attributes = [a for a in attributes if a != best_attribute]

        # Create branches
        if node.threshold is not None:
            # Continuous - binary split
            left_subset = data[data[best_attribute] <= node.threshold]
            right_subset = data[data[best_attribute] > node.threshold]

            self.step_tracker.add_step(
                action='create_branch_continuous',
                description=f'Two branches: {best_attribute} <= {node.threshold:.4f} ({len(left_subset)} samples) and > {node.threshold:.4f} ({len(right_subset)} samples)',
                data={
                    'depth': depth,
                    'attribute': best_attribute,
                    'threshold': node.threshold,
                    'left_size': len(left_subset),
                    'right_size': len(right_subset)
                }
            )

            if len(left_subset) > 0:
                node.branches['<= ' + str(round(node.threshold, 4))] = self._build_tree(
                    data=left_subset,
                    attributes=remaining_attributes,
                    depth=depth + 1,
                    parent_description=f'{best_attribute}<={node.threshold:.2f}'
                )

            if len(right_subset) > 0:
                node.branches['> ' + str(round(node.threshold, 4))] = self._build_tree(
                    data=right_subset,
                    attributes=remaining_attributes,
                    depth=depth + 1,
                    parent_description=f'{best_attribute}>{node.threshold:.2f}'
                )

        else:
            # Discrete - multi-way split
            unique_values = data[best_attribute].unique()

            for value in unique_values:
                subset = data[data[best_attribute] == value]

                self.step_tracker.add_step(
                    action='create_branch_discrete',
                    description=f'Branch: {best_attribute} = {value} ({len(subset)} samples)',
                    data={
                        'depth': depth,
                        'attribute': best_attribute,
                        'value': str(value),
                        'subset_size': len(subset)
                    }
                )

                child_node = self._build_tree(
                    data=subset,
                    attributes=remaining_attributes,
                    depth=depth + 1,
                    parent_description=f'{best_attribute}={value}'
                )

                node.branches[value] = child_node

        return node

    def predict(self, sample):
        """Predict for single sample"""
        if self.tree is None:
            raise ValueError("Model not trained. Call fit() first.")
        return self._predict_sample(sample, self.tree)

    def _predict_sample(self, sample, node):
        """Recursive prediction"""
        if node.is_leaf:
            return node.prediction

        attribute_value = sample[node.attribute] if isinstance(sample, dict) else sample.get(node.attribute)

        if node.threshold is not None:
            if attribute_value <= node.threshold:
                for key in node.branches.keys():
                    if '<=' in str(key):
                        return self._predict_sample(sample, node.branches[key])
            else:
                for key in node.branches.keys():
                    if '>' in str(key):
                        return self._predict_sample(sample, node.branches[key])
        else:
            if attribute_value in node.branches:
                return self._predict_sample(sample, node.branches[attribute_value])

        if node.class_distribution:
            return max(node.class_distribution, key=node.class_distribution.get)
        return None

    def predict_batch(self, data):
        """Predict for multiple samples"""
        predictions = []
        for _, row in data.iterrows():
            pred = self.predict(row.to_dict())
            predictions.append(pred)
        return predictions

    def _calculate_tree_depth(self, node):
        """Calculate tree depth"""
        if node.is_leaf:
            return node.depth
        max_depth = node.depth
        for child in node.branches.values():
            child_depth = self._calculate_tree_depth(child)
            max_depth = max(max_depth, child_depth)
        return max_depth

    def _count_leaves(self, node):
        """Count leaf nodes"""
        if node.is_leaf:
            return 1
        count = 0
        for child in node.branches.values():
            count += self._count_leaves(child)
        return count
