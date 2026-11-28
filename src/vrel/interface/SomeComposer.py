from abc import ABC, abstractmethod

from vrel.entity.ParseTreeNode import ParseTreeNode
from vrel.interface.SomeLogger import SomeLogger
from vrel.processor.semantic_composer.SemanticSentence import SemanticSentence


class SomeComposer(ABC):

    @abstractmethod
    def process(self, parse_tree: ParseTreeNode, logger: SomeLogger) -> SemanticSentence:
        pass
