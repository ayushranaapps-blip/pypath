"""PyPath: learn Python in your terminal, from zero to engineering basics."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORK, SAVE = ROOT / "my_code", ROOT / "progress.json"

# (level, title, lesson, task, check, solution)
LESSONS = [
 ("Beginner", "Print", 'print() shows text: print("hi")', "Print exactly: Hello, World",
  'assert out.strip() == "Hello, World"', 'print("Hello, World")'),
 ("Beginner", "Variables", "A variable names a value: age = 20", "Make name (text) and age (whole number).",
  "assert isinstance(name, str) and type(age) is int", 'name = "A"\nage = 20'),
 ("Beginner", "Math", "Use + - * / and // (whole division), % (remainder).", "Set mins and secs from total = 200 seconds.",
  "assert (mins, secs) == (3, 20)", "total = 200\nmins = total // 60\nsecs = total % 60"),
 ("Beginner", "Strings", 'f-strings mix text and values: f"Hi {name}"', "Write greet(name) that returns 'Hi NAME!' with NAME in capitals.",
  'assert greet("sam") == "Hi SAM!"', 'def greet(name):\n    return f"Hi {name.upper()}!"'),
 ("Beginner", "Conditions", "if / elif / else choose what runs.", "Write sign(n): 'positive', 'negative' or 'zero'.",
  'assert [sign(2), sign(-1), sign(0)] == ["positive", "negative", "zero"]',
  'def sign(n):\n    if n > 0: return "positive"\n    if n < 0: return "negative"\n    return "zero"'),
 ("Beginner", "Loops", "for i in range(1, 4) gives 1, 2, 3.", "Write total(n): add 1 to n using a loop.",
  "assert total(4) == 10 and total(100) == 5050",
  "def total(n):\n    s = 0\n    for i in range(1, n + 1):\n        s += i\n    return s"),
 ("Intermediate", "Lists", "nums = [1, 2]; [x*2 for x in nums] builds a new list.", "Write evens(nums): keep even numbers.",
  "assert evens([1, 2, 3, 4]) == [2, 4]", "def evens(nums):\n    return [x for x in nums if x % 2 == 0]"),
 ("Intermediate", "Dictionaries", "d[key] = value; d.get(key, 0) is a safe read.", "Write count(text): dict of letter counts.",
  'assert count("aab") == {"a": 2, "b": 1}',
  "def count(text):\n    d = {}\n    for c in text:\n        d[c] = d.get(c, 0) + 1\n    return d"),
 ("Intermediate", "Errors", "try / except handles failures.", "Write divide(a, b): return None if b is 0.",
  "assert divide(6, 3) == 2 and divide(1, 0) is None",
  "def divide(a, b):\n    try:\n        return a / b\n    except ZeroDivisionError:\n        return None"),
 ("Intermediate", "Files", 'with open(path, "w") as f: f.write(text)', "Write roundtrip(text): save to note.txt, read it back, return it.",
  'assert roundtrip("yo") == "yo"',
  'def roundtrip(text):\n    with open("note.txt", "w") as f:\n        f.write(text)\n    with open("note.txt") as f:\n        return f.read()'),
 ("Advanced", "Classes", "A class bundles data and methods. __init__ sets it up.", "Make Counter with value (starts 0) and add().",
  "c = Counter(); c.add(); c.add(); assert c.value == 2 and Counter().value == 0",
  "class Counter:\n    def __init__(self):\n        self.value = 0\n    def add(self):\n        self.value += 1"),
 ("Advanced", "Generators", "yield gives values one at a time.", "Write squares(n): yield 0, 1, 4... (n values).",
  "import types; g = squares(3); assert isinstance(g, types.GeneratorType) and list(g) == [0, 1, 4]",
  "def squares(n):\n    for i in range(n):\n        yield i * i"),
 ("Advanced", "Decorators", "A decorator wraps a function to add behaviour.", "Write twice(f): calling the result runs f two times.",
  "a = []; twice(lambda: a.append(1))(); assert len(a) == 2",
  "def twice(f):\n    def wrap(*a, **k):\n        f(*a, **k)\n        return f(*a, **k)\n    return wrap"),
 ("Engineer", "Algorithms", "Binary search halves a sorted list each step.", "Write search(nums, x): index of x, or -1.",
  "assert search([1, 3, 5, 7], 7) == 3 and search([1, 3], 2) == -1 and search([], 1) == -1",
  "def search(nums, x):\n    lo, hi = 0, len(nums) - 1\n    while lo <= hi:\n        mid = (lo + hi) // 2\n        if nums[mid] == x: return mid\n        if nums[mid] < x: lo = mid + 1\n        else: hi = mid - 1\n    return -1"),
 ("Engineer", "Testing", "Good engineers test edge cases.", "Write average(nums): raise ValueError for an empty list.",
  "assert average([2, 4]) == 3\ntry: average([])\nexcept ValueError: pass\nelse: raise AssertionError('empty list must raise ValueError')",
  "def average(nums):\n    if not nums:\n        raise ValueError('empty')\n    return sum(nums) / len(nums)"),
 ("Engineer", "JSON", "APIs speak JSON: json.loads and json.dumps.", "Write names(text): names from a JSON list of users.",
  """assert names('[{"name": "A"}, {"name": "B"}]') == ["A", "B"]""",
  'import json\ndef names(text):\n    return [u["name"] for u in json.loads(text)]'),
]

RUNNER = """
import contextlib, io, sys
code, check = open(sys.argv[1], encoding="utf-8").read(), sys.argv[2]
ns, buf = {"__name__": "lesson"}, io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(compile(code, "your_code", "exec"), ns)
ns["out"] = buf.getvalue()
exec(check, ns)
"""


def grade(path, check):
    try:
        r = subprocess.run([sys.executable, "-c", RUNNER, str(path), check], cwd=path.parent,
                           capture_output=True, text=True, timeout=5, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return "Too slow. Is there an endless loop?"
    if r.returncode == 0:
        return ""
    last = r.stderr.strip().splitlines()[-1]
    return "Not yet: wrong result." if last == "AssertionError" else last


def main():
    WORK.mkdir(exist_ok=True)
    try:
        done = json.loads(SAVE.read_text())["done"]
    except (OSError, ValueError, KeyError):
        done = 0
    while done < len(LESSONS):
        level, title, lesson, task, check, solution = LESSONS[done]
        path = WORK / f"lesson{done + 1:02}.py"
        if not path.exists():
            path.write_text(f"# {task}\n", encoding="utf-8")
        print(f"\n[{level}] {done + 1}/{len(LESSONS)}: {title}\n{lesson}\nTask: {task}")
        print(f"Edit and save: {path}")
        while True:
            try:
                cmd = input("Enter = check, s = solution, q = quit: ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                return
            if cmd == "q":
                return
            if cmd == "s":
                print(solution)
                continue
            error = grade(path, check)
            if not error:
                break
            print(error)
        done += 1
        SAVE.write_text(json.dumps({"done": done}))
        print("Correct!")
    print("\nAll lessons done. Now build a real project!")


if __name__ == "__main__":
    main()
