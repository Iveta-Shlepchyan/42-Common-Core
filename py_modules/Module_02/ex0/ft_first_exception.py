#!/usr/bin/env python3

def input_temperature(temp_str: str) -> int:
    temperature: int = int(temp_str)
    return temperature


def test_temperature() -> None:
    print("=== Garden Temperature ===\n")
    inputs: list[str] = ["25", "abc"]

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
