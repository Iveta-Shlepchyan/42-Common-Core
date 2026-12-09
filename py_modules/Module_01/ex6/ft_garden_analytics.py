#!/usr/bin/env python3


class Plant:
    class _Stats:
        def __init__(self) -> None:
            self._grow_count: int = 0
            self._age_count: int = 0
            self._show_count: int = 0

        def show(self) -> None:
            print(f"Stats: {self._grow_count} grow, "
                  f"{self._age_count} age, {self._show_count} show")

    def __init__(self, name: str, height: float, age: int) -> None:
        self._name: str = name
        self._height: float = 0.0
        self._age: int = 0
        self.set_height(height)
        self.set_age(age)
        self._stats: Plant._Stats = Plant._Stats()

    def show(self) -> None:
        print(
            f"{self._name.capitalize()}: {round(self._height, 1)}cm, "
            f"{self._age} days old"
        )
        self._stats._show_count += 1

    def show_stats(self) -> None:
        print(f"[statistics for {self._name}]")
        self._stats.show()

    def grow(self, growth: float) -> None:
        self._height += growth
        self._stats._grow_count += 1

    def age(self, days: int) -> None:
        self._age += days
        self._stats._age_count += 1

    def set_height(self, height: float) -> None:
        if height < 0:
            print(f"{self._name}: Error, height can't be negative.")
            return
        self._height = height

    def set_age(self, age: int) -> None:
        if age < 0:
            print(f"{self._name}: Error, age can't be negative.")
            return
        self._age = age

    def get_height(self) -> float:
        return self._height

    def get_age(self) -> int:
        return self._age

    @classmethod
    def create_anonymous(cls) -> "Plant":
        return cls("Unknown plant", 0.0, 0)

    @staticmethod
    def is_more_than_year(age: int) -> bool:
        return age > 365


class Flower(Plant):
    def __init__(self, name: str, height: float, age: int, color: str) -> None:
        super().__init__(name, height, age)
        self._color: str = color
        self._blooming: bool = False

    def show(self) -> None:
        super().show()
        print(f"Color: {self._color}")
        if self._blooming:
            print(f"{self._name.capitalize()} is blooming beautifully!")
        else:
            print(f"{self._name.capitalize()} has not bloomed yet")

    def bloom(self) -> None:
        print(f"[asking the {self._name} to bloom]")
        self._blooming = True


class Seed(Flower):
    def __init__(self, name: str, height: float, age: int, color: str) -> None:
        super().__init__(name, height, age, color)
        self._seed_number: int = 0

    def show(self) -> None:
        super().show()
        print(f"Seeds: {self._seed_number}")

    def bloom(self) -> None:
        super().bloom()
        self._seed_number += 42


class Tree(Plant):
    class _Stats(Plant._Stats):
        def __init__(self) -> None:
            super().__init__()
            self._shade_count: int = 0

        def show(self) -> None:
            super().show()
            print(f"{self._shade_count} shade")

    def __init__(self, name: str, height: float, age: int,
                 trunk_diameter: float) -> None:
        super().__init__(name, height, age)
        self._trunk_diameter: float = trunk_diameter
        self._stats: Tree._Stats = Tree._Stats()

    def show(self) -> None:
        super().show()
        print(f"Trunk Diameter: {round(self._trunk_diameter, 1)}cm")

    def produce_shade(self) -> None:
        self._stats._shade_count += 1
        print(f"[asking the {self._name} to produce shade]")
        print(f"Tree {self._name.capitalize()} now produces shade of "
              f"{round(self._height, 1)}cm long and "
              f"{round(self._trunk_diameter, 1)}cm wide.")


def show_plant_stats(plant: Plant) -> None:
    plant.show_stats()


if __name__ == "__main__":
    rose: Flower = Flower("Rose", 15.0, 10, "red")
    oak: Tree = Tree("Oak", 200.0, 365, 5.0)
    sunflower: Seed = Seed("Sunflower", 80.0, 45, "yellow")

    print("=== Garden statistics===")
    print("=== Check year-old")
    print(f"Is 30 days more than a year? -> {Plant.is_more_than_year(30)}")
    print(f"Is 400 days more than a year? -> {Plant.is_more_than_year(400)}")
    print("\n")

    print("=== Flower")
    rose.show()
    show_plant_stats(rose)
    rose.bloom()
    rose.show()
    show_plant_stats(rose)
    print("\n")

    print("=== Tree")
    oak.show()
    show_plant_stats(oak)
    oak.produce_shade()
    show_plant_stats(oak)
    print("\n")

    print("=== Seed")
    sunflower.show()
    print("[make sunflower grow, age and bloom]")
    for _ in range(20):
        sunflower.grow(2.1)
        sunflower.age(1)
    sunflower.bloom()
    sunflower.show()
    show_plant_stats(sunflower)
    print("\n")

    print("=== Anonymous")
    anonymous_plant: Plant = Plant.create_anonymous()
    anonymous_plant.show()
    show_plant_stats(anonymous_plant)
