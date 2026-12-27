from abc import ABC, abstractmethod

from libopensonic.media import Child


class Condition(ABC):
    @abstractmethod
    def meet_condition(self, songs:list[Child]) -> bool:
        return True


class TimeCondition(Condition):
    def __init__(self, minutes:int=0, hours:int=0, days:int=0):
        self._days = days
        self._hours = hours
        self._minutes = minutes
        
        self.total = 0
        self.total += minutes * 60
        self.total += hours * (60 * 60)
        self.total += days * (60 * 60 * 24)
    
    def meet_condition(self, songs):
        total_time = 0
        for song in songs:
            total_time += song.duration
            
        return total_time >= self.total
            
class TrackCountCondition(Condition):
    def __init__(self, count:int):
        self.count = count
        
    def meet_condition(self, songs):
        return len(songs) >= self.count