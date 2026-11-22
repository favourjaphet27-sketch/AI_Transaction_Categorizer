class SuggestionNotFoundError(Exception):
    pass


class SuggestionNotReviewableError(Exception):
    pass


class SuggestionUnchangedError(Exception):
    pass

class DuplicateTransactionError(Exception):
    pass