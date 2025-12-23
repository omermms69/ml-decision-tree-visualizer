"""
StepTracker sinifi - Algoritma adimlarini takip eder
"""
import time

class StepTracker:
    """Algoritma calisma adimlarini kaydeder"""

    def __init__(self):
        self.steps = []
        self.enabled = True

    def add_step(self, action, description, data=None):
        if not self.enabled:
            return
        step = {
            'step_number': len(self.steps) + 1,
            'action': action,
            'description': description,
            'data': data or {},
            'timestamp': time.time()
        }
        self.steps.append(step)

    def get_steps(self):
        return self.steps

    def clear(self):
        self.steps = []

    def disable(self):
        self.enabled = False

    def enable(self):
        self.enabled = True

    def to_dict(self):
        return {
            'total_steps': len(self.steps),
            'steps': self.steps
        }

    def __len__(self):
        return len(self.steps)

    def __repr__(self):
        return f"StepTracker(steps={len(self.steps)}, enabled={self.enabled})"
