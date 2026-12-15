from dataclasses import dataclass

@dataclass
class Rotta:
    id_1 : int
    id_2 : int
    distance : float
    tipo : str

    def __str__(self):
        return f"{self.id_1}, {self.id_2}, {self.distance}, {self.tipo}"

