#!/usr/bin/env python3


def garden_operations(operation_number: int) -> None:
    match operation_number:
        case 0:
            int("abc")
        case 1:
            42/0
        case 2:
            open("nonexistent.txt")
        case 3:
            "Roma" + 42  # type: ignore[operator]
    return


def test_error_types() -> None:
    print("=== Garden Error Types Demo ===")
    for i in [0, 1, 2, 3, 42]:
        try:
            print(f"Testing operation {i}...")
            garden_operations(i)
            print("Operation completed successfully")
        except (ValueError, ZeroDivisionError,
                FileNotFoundError, TypeError) as e:
            print(f"Caught {e.__class__.__name__}: {e}\n")
    print()
    print("All error types tested successfully!")


if __name__ == "__main__":
    test_error_types()
