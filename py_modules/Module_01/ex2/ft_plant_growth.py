#!/usr/bin/env python3


class Plant:
    def __init__(self, p_name: str, p_height: float, p_age: int) -> None:
        self.p_name = p_name
        self.p_height = p_height
        self.p_age = p_age

    def show(self) -> None:
        print(
            f"{self.p_name.capitalize()}: {round(self.p_height, 1)}cm, "
            f"{self.p_age} days old"
        )

    def grow(self, growth: float) -> None:
        self.p_height += growth

    def age(self, days: int) -> None:
        self.p_age += days


if __name__ == "__main__":
    rose: Plant = Plant("Rose", 25.0, 30)
    rose_ih: float = rose.p_height

    print("=== Garden Plant Growth ===")
    rose.show()
    for day in range(1, 8):
        print(f"=== Day {day} ===")
        rose.grow(0.8)
        rose.age(1)
        rose.show()
    print(f"Growth this week: {round(rose.p_height - rose_ih, 1)}cm")
