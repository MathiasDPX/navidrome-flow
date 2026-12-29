from abc import ABC, abstractmethod

from libopensonic.media import Child


class Condition(ABC):
    @abstractmethod
    def is_met_by(self, songs:list[Child]) -> bool:
        return True
    
    def __and__(self, other: "Condition") -> "Condition":
        return _AndCondition(self, other)

    def __or__(self, other: "Condition") -> "Condition":
        return _OrCondition(self, other)
    
    def __invert__(self) -> "Condition":
        return _NotCondition(self)

class TimeCondition(Condition):
    def __init__(self, minutes:int=0, hours:int=0, days:int=0):
        self._days = days
        self._hours = hours
        self._minutes = minutes
        
        self.total = 0
        self.total += minutes * 60
        self.total += hours * (60 * 60)
        self.total += days * (60 * 60 * 24)
    
    def is_met_by(self, songs):
        total_time = 0
        for song in songs:
            total_time += song.duration
            
        return total_time >= self.total
    
    def __repr__(self):
        days = f"{self._days}d" if self._days else None
        hours = f"{self._hours}h" if self._hours else None
        minutes = f"{self._minutes}min" if self._minutes else None
        
        durations = " ".join([x for x in [days, hours, minutes] if x is not None])
        return f"duration >= {durations}"
    
            
class TrackCountCondition(Condition):
    """Stop when there's `count` songs in the playlist"""
    
    def __init__(self, count:int):
        self.count = count
        
    def is_met_by(self, songs):
        return len(songs) >= self.count
    
    def __repr__(self):
        return f"tracks >= {self.count}"
    
class NoCondition(Condition):
    """Run until the generator stop giving tracks"""
    
    def __init__(self):
        super().__init__()
    
    def is_met_by(self, songs):
        return False
    
    def __repr__(self):
        return "∞"
    
class _OrCondition(Condition):
    """Stop when one condition match"""
    
    def __init__(self, *conditions: Condition):
        self._conditions = [
            c for cond in conditions
            for c in (cond._conditions if isinstance(cond, _OrCondition) else [cond])
        ]

    def is_met_by(self, songs):
        return any(c.is_met_by(songs) for c in self._conditions)

    def __repr__(self):
        return "(" + " || ".join(map(repr, self._conditions)) + ")"
    
    
class _AndCondition(Condition):
    """Stop when all conditions match"""
    
    def __init__(self, *conditions: Condition):
        self._conditions = [
            c for cond in conditions
            for c in (cond._conditions if isinstance(cond, _AndCondition) else [cond])
        ]

    def is_met_by(self, songs):
        return all(c.is_met_by(songs) for c in self._conditions)

    def __repr__(self):
        return "(" + " && ".join(map(repr, self._conditions)) + ")"


class _NotCondition(Condition):
    """Stop when the condition doesn't match"""
    
    def __init__(self, condition:Condition):
        self.condition = condition
        
    def is_met_by(self, songs):
        return not self.condition.is_met_by(songs)
    
    def __repr__(self):
        return f"not {self.condition}"
    

if __name__ == "__main__":
    print(TrackCountCondition(100) & ~TimeCondition(hours=2))