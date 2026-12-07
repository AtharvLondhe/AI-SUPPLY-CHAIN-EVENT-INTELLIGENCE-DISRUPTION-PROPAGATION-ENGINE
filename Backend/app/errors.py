class DataValidationError(Exception):
    """CSV madhe chuk astana vaparto. errors = chukanchi list."""

    def __init__(self, errors):
        self.errors = errors
        super().__init__("; ".join(errors))