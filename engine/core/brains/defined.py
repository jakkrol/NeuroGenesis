from .base import BaseBrain
class Defined(BaseBrain):
    """A brain that is defined by a set of rules."""

    def __init__(self):
        super().__init__()
        
    def decide(self, inputs):
        return 0;
