"""
Domain exceptions — src/domain/exceptions.py

Custom exception hierarchy for the domain layer.
These are the ONLY exceptions that should cross the domain boundary
into the application layer.

LAYER: domain — imports NOTHING from outside this package.
"""


class DomainError(Exception):
    """Base class for all domain exceptions."""


class DomainValidationError(DomainError):
    """
    Raised when a domain invariant is violated.

    Examples:
      - Invalid email format
      - Empty required field
      - Business rule violation (e.g. deactivating an already-inactive user)
    """


class EntityNotFoundError(DomainError):
    """
    Raised when a required entity cannot be found.

    The domain layer raises this conceptually; infrastructure translates
    'row not found' into this error.
    """

    def __init__(self, entity_type: str, identifier: str) -> None:
        self.entity_type = entity_type
        self.identifier = identifier
        super().__init__(f"{entity_type} with identifier {identifier!r} not found.")


class DomainConflictError(DomainError):
    """
    Raised when an operation would create a conflicting state.

    Example: attempting to register with an already-used email address.
    """
