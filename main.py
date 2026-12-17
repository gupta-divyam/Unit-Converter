import json
from pathlib import Path
from tempfile import NamedTemporaryFile

file = Path(__file__).with_name("items.json")
fields = ("category", "location", "color")


def load():
    if not file.exists():
        return []


    items = json.loads(file.read_text(encoding="utf-8"))

    if not isinstance(items, list):
        
        raise ValueError("Expected a list of items")

    for x in items:
        if not isinstance(x, dict) or x.get("type") not in ("lost", "found"):
            
            raise ValueError("Invalid report")

        for k in ("name", *fields):
            if not isinstance(x.get(k), str) or not x[k].strip():
                raise ValueError(f"Invalid {k}")

    return items


def save(items):
    
    f = NamedTemporaryFile(dir=file.parent, delete=False)
    temp = Path(f.name)

    try:
        with f:
            
            data = json.dumps(items, indent=2, ensure_ascii=False)
            f.write(data.encode("utf-8"))

        temp.replace(file)
        
    finally:
        
        temp.unlink(missing_ok=True)


def ask(msg):
    while True:
        x = input(msg).strip()

        if x:
            return x

        print("Please enter a value.")


def show(n, x):
    print(f"{n}. {x['type'].title()} - {x['name']} "
          f"({x['category']}, {x['color']}) at {x['location']}")


def search(items, text):
    
    text = text.casefold()
    n = 0

    for i, x in enumerate(items, 1):
        for k in ("type", "name", *fields):
            if text in x[k].casefold():
                show(i, x)
                n += 1
                break

    if n == 0:
        print("No reports found.")


def match(items, x):
    found = []

    for i, y in enumerate(items, 1):
        if y["type"] == x["type"]:
            continue

        n = 0

        for k in fields:
            if y[k].casefold() == x[k].casefold():
                n += 1

        if n >= 2:
            found.append((n, i))

    if not found:
        print("No potential matches.")
        return

    print("Potential matches")

    for n, i in sorted(found, reverse=True):
        print(f"{n}/3", end="  ")
        show(i, items[i - 1])


def add(items, kind):
    x = {"type": kind, "name": ask("Item name: ")}

    for k in fields:
        x[k] = ask(f"{k.title()}: ")

    items.append(x)
    save(items)
    print("Report saved.")
    match(items, x)


def main():
    items = load()
    print("Lost and Found Registry")

    while True:
        print("\n1. Report lost item    2. Report found item")
        print("3. List reports        4. Search")
        print("5. Find matches        6. Remove report")
        print("0. Exit")

        ch = input("Choice: ").strip()

        if ch == "0":
            break
        elif ch == "1":
            add(items, "lost")
        elif ch == "2":
            add(items, "found")
        elif ch == "3":
            search(items, "")
        elif ch == "4":
            search(items, ask("Search for: "))
        elif ch in ("5", "6"):
            search(items, "")

            if not items:
                continue

            try:
                n = int(input("Report number: "))
            except ValueError:
                print("Invalid number.")
                continue

            if not 1 <= n <= len(items):
                print("Report not found.")
                continue

            if ch == "5":
                match(items, items[n - 1])
            else:
                ans = input("Remove this report? (y/n): ").strip().lower()

                if ans == "y":
                    items.pop(n - 1)
                    save(items)
                    print("Report removed.")
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print()
    except (OSError, ValueError) as e:
        print(f"Registry error: {e}")
