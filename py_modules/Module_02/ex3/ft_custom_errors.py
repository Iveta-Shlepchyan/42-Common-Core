#!/usr/bin/env python3

class GardenError(Exception):

    def __init__(self, message: str = "Unknown garden error") -> None:
        super().__init__(message)


class PlantError(GardenError):

    def __init__(self, message: str = "Unknown plant error") -> None:
        super().__init__(message)


class WaterError(GardenError):

    def __init__(self, message: str = "Unknown water error") -> None:
        super().__init__(message)


def raise_plant_error(msg: str) -> None:
    raise PlantError(msg)


def raise_water_error(msg: str) -> None:
    raise WaterError(msg)


def test_error_types() -> None:
    print("=== Custom Garden Errors Demo ===\n")

    print("Testing PlantError...")
    try:
        raise_plant_error("The tomato plant is wilting!")
    except PlantError as e:
        print(f"Caught {e.__class__.__name__}: {e}\n")

    print("Testing WaterError...")
    try:
        raise_water_error("Not enough water in the tank!")
    except WaterError as e:
        print(f"Caught {e.__class__.__name__}: {e}\n")

    print("Testing catching all garden errors..")
    try:
        raise_plant_error("The tomato plant is wilting!")
    except GardenError as e:
        print(f"Caught GardenError: {e}")
    try:
        raise_water_error("Not enough water in the tank!")
    except GardenError as e:
        print(f"Caught GardenError: {e}")

    print()
    print("All error types tested successfully!")


if __name__ == "__main__":
    test_error_types()
