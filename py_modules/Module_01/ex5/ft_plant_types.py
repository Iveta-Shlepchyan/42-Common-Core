#!/usr/bin/env python3


class Plant:
    def __init__(self, name: str, height: float, age: int) -> None:
        self._name: str = name
        self.set_height(height)
        self.set_age(age)

    def show(self) -> None:
        print(
            f"{self._name.capitalize()}: {round(self._height, 1)}cm, "
            f"{self._age} days old"
        )

    def grow(self, growth: float) -> None:
        self._height += growth

    def age(self, days: int) -> None:
        self._age += days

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


class Tree(Plant):
    def __init__(self, name: str, height: float, age: int,
                 trunk_diameter: float) -> None:
        super().__init__(name, height, age)
        self._trunk_diameter: float = trunk_diameter

    def show(self) -> None:
        super().show()
        print(f"Trunk Diameter: {round(self._trunk_diameter, 1)}cm")

    def produce_shade(self) -> None:
        print(f"[asking the {self._name} to produce shade]")
        print(f"Tree {self._name.capitalize()} now produces shade of "
              f"{round(self._height, 1)}cm long and "
              f"{round(self._trunk_diameter, 1)}cm wide.")


class Vegetable(Plant):
    def __init__(self, name: str, height: float, age: int,
                 harvest_season: str) -> None:
        super().__init__(name, height, age)
        self._harvest_season: str = harvest_season
        self._nutritional_value: float = 0.0

    def show(self) -> None:
        super().show()
        print(f"Harvest Season: {self._harvest_season}")
        print(f"Nutritional Value: {round(self._nutritional_value)}")

    def grow(self, growth: float) -> None:
        super().grow(growth)
        self._nutritional_value += growth * 0.042

    def age(self, days: int) -> None:
        super().age(days)
        self._nutritional_value += days * 0.5


if __name__ == "__main__":
    rose: Flower = Flower("Rose", 15.0, 10, "red")
    oak: Tree = Tree("Oak", 200.0, 365, 5.0)
    tomato: Vegetable = Vegetable("Tomato", 5.0, 10, "April")

    print("=== Garden Plant Types===")
    print("=== Flower")
    rose.show()
    rose.bloom()
    rose.show()
    print("\n")

    print("=== Tree")
    oak.show()
    oak.produce_shade()
    print("\n")

    print("=== Vegetable")
    tomato.show()
    print("[make tomato grow and age for 20 days]")
    for _ in range(20):
        tomato.grow(2.1)
        tomato.age(1)
    tomato.show()
