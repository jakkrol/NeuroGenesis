from engine.core.brains.base import BaseBrain

class Defined(BaseBrain):
    """A brain that is defined by a set of rules."""

    def __init__(self):
        super().__init__()
        

    def process(self, input_data):
        for rule in self.rules:
            if rule.matches(input_data):
                return rule.apply(input_data)
        return None