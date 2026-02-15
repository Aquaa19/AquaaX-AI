# tools/base.py
from abc import ABC, abstractmethod

class BaseTool(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        """The unique name of the tool."""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """A detailed description of what the tool does."""
        pass

    @property
    @abstractmethod
    def parameters(self) -> dict:
        """JSON Schema of the tool's input parameters."""
        pass

    @abstractmethod
    def run(self, **kwargs) -> str:
        """The execution logic for the tool."""
        pass