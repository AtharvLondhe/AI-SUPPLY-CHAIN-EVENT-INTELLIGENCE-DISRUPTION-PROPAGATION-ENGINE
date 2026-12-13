class DataValidationError(Exception):
    """Raised when uploaded CSV data fails schema or business validation."""

    def __init__(self, errors):
        self.errors = errors
        super().__init__("; ".join(errors))