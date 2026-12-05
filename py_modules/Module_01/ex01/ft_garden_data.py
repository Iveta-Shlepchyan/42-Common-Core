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


if __name__ == "__main__":
    rose: Plant = Plant("Rose", 25, 30)
    tulip: Plant = Plant("Tulip", 80, 45)
    cactus: Plant = Plant("Cactus", 15, 120)

    print("=== Garden Plant Registry ===")
    print(rose.show())
    print(tulip.show())
    print(cactus.show())
