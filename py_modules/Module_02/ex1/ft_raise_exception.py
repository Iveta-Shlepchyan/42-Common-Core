#!/usr/bin/env python3

MIN_TEMP = 0
MAX_TEMP = 40


def input_temperature(temp_str: str) -> int:
    temperature: int = int(temp_str)
    check_range(temperature)
    return temperature


def check_range(temp: int) -> None:
    if temp < MIN_TEMP:
        raise ValueError(f"{temp}°C is too cold for plants (min {MIN_TEMP}°C)")
    if temp > MAX_TEMP:
        raise ValueError(f"{temp}°C is too hot for plants (max {MAX_TEMP}°C)")


def test_temperature() -> None:
    print("=== Garden Temperature Checker ===\n")
    inputs: list[str] = ["25", "abc", "100", "-50"]

    for input in inputs:
        try:
            print(f"Input data is '{input}'")
            result: int = input_temperature(input)
        except ValueError as e:
            print(f"Caught input_temperature error: {e}\n")
        else:
            print(f"Temperature is now {result}°C\n")

    print("All tests completed - program didn't crash!")


if __name__ == "__main__":
    test_temperature()
