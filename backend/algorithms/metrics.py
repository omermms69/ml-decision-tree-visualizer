"""
Karar agaci metrikleri - Entropy, Information Gain, Gain Ratio
"""
import numpy as np
import pandas as pd


def calculate_entropy(target_column):
    """Shannon Entropy hesapla"""
    if len(target_column) == 0:
        return 0.0
    proportions = target_column.value_counts(normalize=True)
    entropy = 0.0
    for p in proportions:
        if p > 0:
            entropy -= p * np.log2(p)
    return entropy


def calculate_class_distribution(target_column):
    """Sinif dagilimini hesapla"""
    return target_column.value_counts().to_dict()


def calculate_information_gain(data, attribute, target, threshold=None):
    """Information Gain hesapla"""
    total_entropy = calculate_entropy(data[target])

    if threshold is None:
        values = data[attribute].unique()
        weighted_entropy = 0.0
        for value in values:
            subset = data[data[attribute] == value]
            weight = len(subset) / len(data)
            subset_entropy = calculate_entropy(subset[target])
            weighted_entropy += weight * subset_entropy
    else:
        left_subset = data[data[attribute] <= threshold]
        right_subset = data[data[attribute] > threshold]
        left_weight = len(left_subset) / len(data)
        right_weight = len(right_subset) / len(data)
        left_entropy = calculate_entropy(left_subset[target]) if len(left_subset) > 0 else 0
        right_entropy = calculate_entropy(right_subset[target]) if len(right_subset) > 0 else 0
        weighted_entropy = (left_weight * left_entropy) + (right_weight * right_entropy)

    information_gain = total_entropy - weighted_entropy
    return information_gain


def calculate_split_info(attribute_column, threshold=None):
    """Split Information hesapla"""
    total_count = len(attribute_column)

    if threshold is None:
        proportions = attribute_column.value_counts(normalize=True)
    else:
        left_count = (attribute_column <= threshold).sum()
        right_count = total_count - left_count
        if left_count == 0 or right_count == 0:
            return 0.0
        proportions = pd.Series([left_count / total_count, right_count / total_count])

    split_info = 0.0
    for p in proportions:
        if p > 0:
            split_info -= p * np.log2(p)
    return split_info


def calculate_gain_ratio(data, attribute, target, threshold=None):
    """Gain Ratio hesapla"""
    info_gain = calculate_information_gain(data, attribute, target, threshold)
    split_info = calculate_split_info(data[attribute], threshold)

    if split_info == 0 or split_info < 0.0001:
        return 0.0

    gain_ratio = info_gain / split_info
    return gain_ratio


def is_continuous(series):
    """Ozniteligin surekli olup olmadigini belirle"""
    if not pd.api.types.is_numeric_dtype(series):
        return False
    unique_ratio = series.nunique() / len(series)
    return unique_ratio > 0.1


def find_best_threshold(data, attribute, target):
    """Surekli oznitelik icin en iyi bolme esigini bul"""
    sorted_values = sorted(data[attribute].unique())

    if len(sorted_values) < 2:
        return None, 0.0

    best_threshold = None
    best_gain_ratio = -float('inf')

    for i in range(len(sorted_values) - 1):
        threshold = (sorted_values[i] + sorted_values[i + 1]) / 2
        gain_ratio = calculate_gain_ratio(data, attribute, target, threshold)

        if gain_ratio > best_gain_ratio:
            best_gain_ratio = gain_ratio
            best_threshold = threshold

    return best_threshold, best_gain_ratio


def calculate_gini_index(target_column):
    """Gini Index hesapla"""
    if len(target_column) == 0:
        return 0.0
    proportions = target_column.value_counts(normalize=True)
    gini = 1.0 - sum(p**2 for p in proportions)
    return gini
