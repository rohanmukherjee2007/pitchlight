class StatisticError(Exception):
    """Statistic not generated error"""

    def __init__(self, message):
        self.message = message
        super().__init__(self.message)
