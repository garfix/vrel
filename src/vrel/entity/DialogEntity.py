from vrel.core.constants import (
    SYN_FUNCTION_INDIRECT_OBJECT,
    SYN_FUNCTION_OBJECT,
    SYN_FUNCTION_OBLIQUE,
    SYN_FUNCTION_SUBJECT,
)
from vrel.entity.Id import Id
from vrel.entity.Mention import Mention

# how much a mention with this function adds to the saliency of the entity
WEIGHTS = {
    SYN_FUNCTION_SUBJECT: 3,
    SYN_FUNCTION_OBJECT: 2,
    SYN_FUNCTION_INDIRECT_OBJECT: 1,
    SYN_FUNCTION_OBLIQUE: 1,
}

# older mentions are forgotten
MAX_SENTENCES_AGO = 4


class DialogEntity:
    """
    An entity that is mentioned in the dialog. It may be known by several ids.
    """

    ids: list[Id]
    mentions: list[Mention]

    def __init__(self, ids: list[Id], mentions: list[Mention]):
        self.ids = ids
        self.mentions = mentions

    def add_mention(self, mention: Mention):
        # only different mentions count
        if mention not in self.mentions:
            self.mentions.append(mention)

    def remove_mentions(self, sentence_number: int):
        remaining = []
        for mention in self.mentions:
            if mention.sentence_number != sentence_number:
                remaining.append(mention)
        self.mentions = remaining

    def get_saliency(self, sentence_number: int) -> float:
        saliency = 0
        for mention in self.mentions:
            sentences_ago = sentence_number - mention.sentence_number
            if sentences_ago <= MAX_SENTENCES_AGO:
                saliency += WEIGHTS[mention.syntactic_function] / 2**sentences_ago
        return saliency

    def __repr__(self):
        return f"DE ids: {self.ids} | mentions: {self.mentions}"
