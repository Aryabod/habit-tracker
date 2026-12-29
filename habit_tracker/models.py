"""The classes Periodicity, Daily, Weekly and Habit."""

from abc import ABC, abstractmethod
from collections.abc import Iterable
from datetime import date, datetime, timedelta

class Periodicity(ABC):
    """How often a habit has to be done."""

    name: str

    @abstractmethod
    def period_start(self, moment:date) -> date:
        """Return the first day of the period."""

    
    @staticmethod
    def from_name(name: str) -> "Periodicity":
        """Create a periodicity from its name, e.g. "daily"."""
        for subclass in Periodicity.__subclasses__():
            if subclass.name == name:
                return subclass()
        raise ValueError(f"Unknown periodicity '{name}'.")

class Daily(Periodicity):
    """One calendar day."""

    name = "daily"

    def period_start(self, moment: date) -> date:
        return date(moment.year, moment.month, moment.day)
    
class Weekly(Periodicity):
    """One week from Monday to Sunday."""

    name = "weekly"

    def period_start(self, moment:date) -> date:
        day = date(moment.year, moment.month, moment.day)
        return day - timedelta(days=day.weekday())
    
class Habit:
    """A task that should be done once in every period."""

    def __init__(
            self,
            name: str,
            periodicity: str,
            description: str = "",
            created_at: datetime | None = None,
            completions: Iterable[datetime] = (),
    ) -> None:
        if not name.strip():
            raise ValueError("The name of a habit must not be empty.")
        self.name = name.strip()
        self.description = description
        self.periodicity = Periodicity.from_name(periodicity)
        self.created_at = created_at or current_time()
        self._completions = sorted(completions)

    @property
    def completions(self) -> tuple[datetime, ...]:
        """All check-offs, oldest first."""
        return tuple(self._completions)
    
    def check_off(self, moment:datetime | None = None) -> datetime:
        """Add a check-off and return its time (default: now)."""
        now = current_time()
        moment = moment or now
        if moment > now:
            raise ValueError("A check-off cannot be in the future.")
        if moment < self.created_at:
            raise ValueError(
                f"'{self.name}' was only created on {self.created_at:%Y-%m-%d %H:%M}."
            )
        self._completions.append(moment)
        self._completions.sort()
        return moment

def current_time() -> datetime:
    return datetime.now().replace(microsecond=0)

        
        


