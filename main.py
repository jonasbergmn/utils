from typing import Callable, NoReturn, Any
from dataclasses import dataclass
from abc import ABC, abstractmethod

class Option[T](ABC):
    """Abstract Base Class defining the Option Monad interface."""

    @abstractmethod
    def is_some(self) -> bool: ...

    @abstractmethod
    def is_none(self) -> bool: ...

    @abstractmethod
    def unwrap(self) -> T: ...

    @abstractmethod
    def map[TResult](self, func: Callable[[T], TResult]) -> "Option[TResult]": ...

    @abstractmethod
    def unwrap_or(self, default: T) -> T: ...

    @abstractmethod
    def and_then[TResult](self, func: Callable[[T], "Option[TResult]"]) -> "Option[TResult]": ...

    @abstractmethod
    def match[TResult](
        self,
        some_func: Callable[[T], TResult],
        none_func: Callable[[], TResult],
    ) -> TResult: ...

    def __bool__(self) -> bool:
        return self.is_some()

@dataclass(frozen=True, slots=True)
class Some[T](Option[T]):
    """Represents the presence of a value."""
    value: T

    def is_some(self) -> bool: return True

    def is_none(self) -> bool: return False

    def unwrap(self) -> T:
        return self.value

    def map[TResult](self, func: Callable[[T], TResult]) -> Option[TResult]:
        return Some(func(self.value))

    def unwrap_or(self, default: T) -> T:
        return self.value

    def and_then[TResult](self, func: Callable[[T], Option[TResult]]) -> Option[TResult]:
        return func(self.value)

    def match[TResult](
        self, some_func: Callable[[T], TResult], none_func: Callable[[], TResult]
    ) -> TResult:
        return some_func(self.value)

class _Nothing(Option[Any]):
    """A singleton representing the absence of a value."""
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def is_some(self) -> bool: return False

    def is_none(self) -> bool: return True

    def unwrap(self) -> NoReturn:
        raise ValueError("Called unwrap on a Nothing value")

    def map[TResult](self, func: Callable[[Any], TResult]) -> Option[TResult]:
        return self

    def unwrap_or[TResult](self, default: TResult) -> TResult:
        return default

    def and_then[TResult](self, func: Callable[[Any], Option[TResult]]) -> Option[TResult]:
        return self

    def match[TResult](
        self, some_func: Callable[[Any], TResult], none_func: Callable[[], TResult]
    ) -> TResult:
        return none_func()

    def __repr__(self) -> str:
        return "Nothing()"

# Exported singleton instance to reduce memory usage and ensure consistent behavior across the codebase
Nothing = _Nothing()