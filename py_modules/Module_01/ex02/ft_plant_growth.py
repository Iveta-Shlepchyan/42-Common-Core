class Plant:
    def __init__(self, name: str, height: int, age: int) -> None:
        self.name = name
        self.height = height
        self.age = age

    def show(self) -> str:
        return (
            f"{self.name.capitalize()}: {self.height}cm, "
            f"{self.age} days old"
        )

    def grow(self, growth: int) -> None:
        self.height += growth

    def age(self, days: int) -> None:
        self.age += days


if __name__ == "__main__":
    rose: Plant = Plant("Rose", 25, 30)

    print("=== Garden Plant Growth ===")
    print(rose.show())
    for day in range(1, 8):
        print(f"=== Day {day} ===")
        rose.grow(0.8)
        rose.age(1)
        print(rose.show())
