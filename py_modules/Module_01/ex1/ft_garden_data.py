#!/usr/bin/env python3

class Plant:
    def __init__(self, name: str, height: float, age: int) -> None:
        self.name = name
        self.height = height
        self.age = age

    def show(self) -> None:
        print(
            f"{self.name.capitalize()}: {self.height}cm, "
            f"{self.age} days old"
        )


if __name__ == "__main__":
    rose: Plant = Plant("Rose", 25.0, 30)
    tulip: Plant = Plant("Tulip", 80.0, 45)
    cactus: Plant = Plant("Cactus", 15.0, 120)

    print("=== Garden Plant Registry ===")
    rose.show()
    tulip.show()
    cactus.show()
