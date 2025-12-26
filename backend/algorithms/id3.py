"""
ID3 (Iterative Dichotomiser 3) Algoritmasi
Information Gain kullanarak oznitelik secimi yapar
"""
import pandas as pd
import numpy as np
from backend.models.tree_node import TreeNode
from backend.models.step_tracker import StepTracker
from backend.algorithms.metrics import (
    calculate_entropy,
    calculate_information_gain,
    calculate_class_distribution
)


class ID3:
    """ID3 Karar Agaci Algoritmasi"""

    def __init__(self, max_depth=10, min_samples_split=2, step_tracker=None):
        import sys
        print(f"ID3.__init__ received step_tracker: {step_tracker}, id = {id(step_tracker) if step_tracker is not None else 'None'}", file=sys.stderr, flush=True)
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.step_tracker = step_tracker if step_tracker is not None else StepTracker()
        print(f"ID3.__init__ assigned self.step_tracker id = {id(self.step_tracker)}, steps = {len(self.step_tracker)}", file=sys.stderr, flush=True)
        self.tree = None
        self.target_attribute = None
        self.feature_attributes = None

    def fit(self, data, target_attribute, feature_attributes=None):
        """Karar agacini egit"""
        import sys
        print(f"ID3 FIT CALLED! step_tracker = {self.step_tracker}, enabled = {self.step_tracker.enabled}", file=sys.stderr, flush=True)

        self.target_attribute = target_attribute

        if feature_attributes is None:
            self.feature_attributes = [col for col in data.columns if col != target_attribute]
        else:
            self.feature_attributes = feature_attributes

        print(f"ID3: Adding first step...", file=sys.stderr, flush=True)
        self.step_tracker.add_step(
            action='start_algorithm',
            description=f'ID3 started. Dataset: {len(data)} samples, {len(self.feature_attributes)} features',
            data={
                'total_samples': len(data),
                'features': self.feature_attributes,
                'target': target_attribute
            }
        )
        print(f"ID3: After adding first step, step_tracker has {len(self.step_tracker)} steps", file=sys.stderr, flush=True)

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
            description=f'ID3 completed. Total {len(self.step_tracker)} steps',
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

        # Stop condition 1: Pure node
        if len(data[self.target_attribute].unique()) == 1:
            node.is_leaf = True
            node.prediction = data[self.target_attribute].iloc[0]

            self.step_tracker.add_step(
                action='create_leaf_pure',
                description=f'{parent_description} -> Leaf (pure): {node.prediction}',
                data={
                    'depth': depth,
                    'prediction': node.prediction,
                    'samples': node.sample_count,
                    'reason': 'pure_node'
                }
            )
            return node

        # Stop condition 2: No attributes left
        if len(attributes) == 0:
            node.is_leaf = True
            node.prediction = data[self.target_attribute].mode()[0]

            self.step_tracker.add_step(
                action='create_leaf_no_attributes',
                description=f'{parent_description} -> Leaf (no attrs): {node.prediction}',
                data={
                    'depth': depth,
                    'prediction': node.prediction,
                    'samples': node.sample_count,
                    'reason': 'no_attributes'
                }
            )
            return node

        # Stop condition 3: Max depth
        if depth >= self.max_depth:
            node.is_leaf = True
            node.prediction = data[self.target_attribute].mode()[0]

            self.step_tracker.add_step(
                action='create_leaf_max_depth',
                description=f'{parent_description} -> Leaf (max depth): {node.prediction}',
                data={
                    'depth': depth,
                    'prediction': node.prediction,
                    'samples': node.sample_count,
                    'reason': 'max_depth_reached'
                }
            )
            return node

        # Stop condition 4: Too few samples
        if node.sample_count < self.min_samples_split:
            node.is_leaf = True
            node.prediction = data[self.target_attribute].mode()[0]

            self.step_tracker.add_step(
                action='create_leaf_min_samples',
                description=f'{parent_description} -> Leaf (min samples): {node.prediction}',
                data={
                    'depth': depth,
                    'prediction': node.prediction,
                    'samples': node.sample_count,
                    'reason': 'min_samples'
                }
            )
            return node

        # Calculate Information Gain for each attribute
        gains = {}
        for attr in attributes:
            gain = calculate_information_gain(data, attr, self.target_attribute)
            gains[attr] = gain

        self.step_tracker.add_step(
            action='calculate_information_gains',
            description=f'Depth {depth}: Information Gain calculated',
            data={
                'depth': depth,
                'information_gains': {k: round(v, 4) for k, v in gains.items()},
                'entropy': round(calculate_entropy(data[self.target_attribute]), 4),
                'samples': node.sample_count
            }
        )

        # Select best attribute
        best_attribute = max(gains, key=gains.get)
        node.attribute = best_attribute
        node.information_gain = gains[best_attribute]

        self.step_tracker.add_step(
            action='select_best_attribute',
            description=f'{parent_description} -> Selected: "{best_attribute}" (IG: {node.information_gain:.4f})',
            data={
                'depth': depth,
                'best_attribute': best_attribute,
                'information_gain': node.information_gain,
                'information_gains': {k: round(v, 4) for k, v in gains.items()},
                'samples': node.sample_count
            }
        )

        # Remaining attributes
        remaining_attributes = [a for a in attributes if a != best_attribute]

        # Create branches
        unique_values = data[best_attribute].unique()

        for value in unique_values:
            subset = data[data[best_attribute] == value]

            self.step_tracker.add_step(
                action='create_branch',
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

        if attribute_value in node.branches:
            return self._predict_sample(sample, node.branches[attribute_value])
        else:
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
