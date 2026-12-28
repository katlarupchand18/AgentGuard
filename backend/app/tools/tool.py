from collections.abc import Callable
from dataclasses import dataclass


@dataclass
class Tool:
    name: str
    description: str
    function: Callable[..., str]

    def execute(self, **kwargs) -> str:
        return self.function(**kwargs)
