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
    plants: list[Plant] = [
        Plant("Rose", 25, 30),
        Plant("Tulip", 80, 45),
        Plant("Cactus", 15, 120),
        Plant("Sunflower", 150, 60),
        Plant("Daisy", 30, 20)
    ]

    print("=== Plant Factory Output ===")
    for plant in plants:
        print(f"Created: {plant.show()}")
