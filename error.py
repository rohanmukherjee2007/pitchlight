# Custom exceptions so callers can catch these specific situations separately from
# genuine bugs (e.g. a KeyError from an unexpected API response)


class StatisticError(Exception):
    """Statistic not generated error"""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(self.message)


class FixtureError(Exception):
    """Team is not currently playing any match"""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(self.message)
