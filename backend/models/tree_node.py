"""
TreeNode sinifi - Karar agaci dugum yapisi
"""

class TreeNode:
    """Karar agacindaki bir dugumu temsil eder"""

    def __init__(self):
        self.attribute = None          
        self.threshold = None          
        self.branches = {}             
        self.prediction = None         
        self.samples = []              
        self.sample_count = 0          
        self.entropy = 0.0             
        self.information_gain = 0.0    
        self.gain_ratio = 0.0          
        self.is_leaf = False           
        self.depth = 0                 
        self.class_distribution = {}   

    def to_dict(self):
        """Dugumu JSON serilestirilebilir dict'e donustur"""
        result = {
            'attribute': self.attribute,
            'threshold': self.threshold,
            'prediction': self.prediction,
            'sample_count': self.sample_count,
            'entropy': round(self.entropy, 4),
            'information_gain': round(self.information_gain, 4),
            'gain_ratio': round(self.gain_ratio, 4),
            'is_leaf': self.is_leaf,
            'depth': self.depth,
            'class_distribution': self.class_distribution,
            'branches': {}
        }

        for value, child in self.branches.items():
            result['branches'][str(value)] = child.to_dict()

        return result

    def __repr__(self):
        if self.is_leaf:
            return f"Leaf(prediction={self.prediction}, samples={self.sample_count})"
        else:
            return f"Node(attribute={self.attribute}, samples={self.sample_count}, branches={len(self.branches)})"
