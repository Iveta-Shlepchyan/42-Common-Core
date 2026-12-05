def ft_count_harvest_recursive() -> None:
    days_until_harvest = int(input("Days until harvest: "))

    def count_days(day: int) -> None:
        if day > days_until_harvest:
            print("Harvest time!")
            return
        print(f"Day {day}")
        count_days(day + 1)
    count_days(1)
