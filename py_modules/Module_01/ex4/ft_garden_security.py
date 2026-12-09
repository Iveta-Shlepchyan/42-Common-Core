#!/usr/bin/env python3


class Plant:
    def __init__(self, name: str, height: float, age: int) -> None:
        self._name: str = name
        self.set_height(height)
        self.set_age(age)

    def show(self) -> None:
        print(
            f"{self._name.capitalize()}: {self._height}cm, "
            f"{self._age} days old"
        )

    def grow(self, growth: float) -> None:
        self._height += growth

    def age(self, days: int) -> None:
        self._age += days

    def set_height(self, height: float) -> None:
        if height < 0:
            print(f"{self._name}: Error, height can't be negative.")
            print("Height update rejected.")
            return
        self._height = height
        print(f"Height updated: {self._height}cm.")

    def set_age(self, age: int) -> None:
        if age < 0:
            print(f"{self._name}: Error, age can't be negative.")
            print("Age update rejected.")
            return
        self._age = age
        print(f"Age updated: {self._age} days.")

    def get_height(self) -> float:
        return self._height

    def get_age(self) -> int:
        return self._age


if __name__ == "__main__":
    rose: Plant = Plant("Rose", 15.0, 10)

    print("=== Garden Security System ===")
    print("Plant created: ", end="")
    rose.show()
    print()
    rose.set_height(25)
    rose.set_age(30)
    print()
    rose.set_height(-10)
    rose.set_age(-5)
    print()
    print("Current state: ", end="")
    rose.show()
