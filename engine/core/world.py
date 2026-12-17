import random
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple

from .config import EMPTY, ORGANISM, MAX_ENERGY, DIRECTIONS, WALL
from .organism import Organism, DNA
from .rules.base import WorldRule

from .events import EventEmitter

class World(EventEmitter):
    def __init__(self, width, height):
        super().__init__()
        self.width = width
        self.height = height
        self.organisms: List[Organism] = []
        self.org_positions: Dict[Tuple[int, int], Organism] = {}
        self.rules: List[WorldRule] = []
        self.passable: Set[int] = {EMPTY}
        self.world_grid = self._empty_grid()

        self.canal_map: List[str] = []


    # ------------- prep inputs ----------------
    def calc_additional_dims(self) -> int:
        total_additional = 0
        for rule in self.rules:
            total_additional += rule.additional_inputs
        return total_additional

    # -------------- rules ----------------
    def add_rule(self, rule: WorldRule) -> None:
        if self.get_rule(rule.name) is not None:
            return None # Albo error
        self.rules.append(rule)
        rule.on_attach(self)
        # może potem wrzucić to do reset
        self.rules.sort(key=lambda rule: rule.priority, reverse=True)
        self._calc_canal_map(rule) #Mapping canals

    # -------------- calculating map for input canals ------------
    def _calc_canal_map(self, rule: WorldRule) -> None:
        #to create asap :)
        if rule.additional_inputs > 0:
            pass
        pass

    def remove_rule(self, rule: WorldRule) -> None:
        if self.get_rule(rule.name) is not None:
            self.rules.remove(rule)
            rule.on_detach(self)
        


    def get_rule(self, name:str) -> Optional[WorldRule]:
        for rule in self.rules:
            if rule.name == name:
                return rule
        return None


    # --------------- grid ------------------
    def _empty_grid(self):
        return [[EMPTY for _ in range(self.height)] for _ in range(self.width)]

    def reset(self) -> None:
        self.world_grid = self._empty_grid()
        self.organisms = []
        self.org_positions = {}
        for rule in self.rules:
            rule.on_start(self)

    def scatter(self, cell_code: int, count: int) -> int:
        placed = 0
        for _ in range(count):
            while True:
                pos_x = random.randint(0, self.width - 1)
                pos_y = random.randint(0, self.height - 1)
                if self.world_grid[pos_x][pos_y] == EMPTY:
                    break
            self.world_grid[pos_x][pos_y] = cell_code
            placed += 1
        return placed

    def clear_cells(self, cell_code: int) -> None:
        for x in range(self.width):
            for y in range(self.height):
                if self.world_grid[x][y] == cell_code:
                    self.world_grid[x][y] = EMPTY

    #-------------------- organisms ------------------------
    def kill(self, organism: Organism) -> None:
        organism.is_alive = False
        if self.org_positions.get((organism.x, organism.y)) is organism:
            del self.org_positions[(organism.x, organism.y)]
            self.world_grid[organism.x][organism.y] = EMPTY
        self.emit("organism_died", organism)

    def spawn_organism(self, brain, dna: Optional[DNA] = None, pos: Optional[Tuple[int, int]] = None) -> Optional[Organism]:
        # Dodać obsługę gdy pos istnieje
        while True:
            pos_x = random.randint(0, self.width - 1)
            pos_y = random.randint(0, self.height - 1)
            if self.world_grid[pos_x][pos_y] == EMPTY:
                break
        if dna is None:
            dna = DNA(MAX_ENERGY)
        o = Organism(pos_x, pos_y, dna, brain)
        self.organisms.append(o)
        self.org_positions[(pos_x, pos_y)] = o
        self.world_grid[pos_x][pos_y] = ORGANISM
        return o
    #------------------- step ------------------------------
    def step(self):
        for org in list(self.organisms):
            if org.is_alive == False:
                continue
            org.age += 1
            #org.decide(self.get_orientation(org))
            dx, dy = DIRECTIONS[org.decide(self.get_orientation(org))]
            tx = org.x + dx
            ty = org.y + dy
            self.act(org, tx, ty)
            for rule in self.rules:
                if org.is_alive == False:
                    break
                rule.on_organism_tick(self, org)
            if org.is_alive == False:
                self.kill(org)
        self.organisms = [o for o in self.organisms if o.is_alive]

        # Simulation should be stopped so it will emit only once
        if len(self.organisms) == 0:
            self.emit("all_dead")


    def get_orientation(self, organism: Organism):
        # It will be good if vision will be taking 2 celss in all dirs instead of one
        vision = []
        for dx, dy in DIRECTIONS:
            tx = organism.x + dx
            ty = organism.y + dy
            if not (0 <= tx < self.width and 0 <= ty < self.height):
                vision.append(WALL)
            else:
                vision.append(self.world_grid[tx][ty])

        for rule in self.rules:
            if rule.additional_inputs > 0:
                for i, (dx, dy) in enumerate(DIRECTIONS):
                    tx = organism.x + dx
                    ty = organism.y + dy
                    if not (0 <= tx < self.width and 0 <= ty < self.height):
                        vision.append(0)
                        continue
                    content = self.world_grid[tx][ty]
                    info = rule.get_tile_info(self, tx, ty, content)
                    vision.append(info)
        return vision
        

    def act(self, organism: Organism, x: int, y: int):
        if not (0 <= x < self.width and 0 <= y < self.height):
            return                     

        content = self.world_grid[x][y]

        if content in self.passable:
            self.world_grid[organism.x][organism.y] = EMPTY
            del self.org_positions[(organism.x, organism.y)]
            organism.x, organism.y = x, y
            self.world_grid[organism.x][organism.y] = ORGANISM
            self.org_positions[(x, y)] = organism  
            for rule in self.rules:
                if rule.on_enter(self, organism, x, y, content):
                    break # Na razie wywołujemy tylko jedno zachowanie/zasadę, może w przyszłoci pojawi się wiele akcji na jedną kratkę
        else:
            for rule in self.rules:
                if rule.on_blocked(self, organism, x, y, content):
                    break # Tak jak powyżej