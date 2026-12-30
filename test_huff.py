import os
import subprocess
import sys
import tempfile

HUFF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "huff.py")
os.chdir(tempfile.mkdtemp()) 


def huff(command, source, target):
    return subprocess.run([sys.executable, HUFF, command, source, target], capture_output=True)


def save(path, data):
    with open(path, "wb") as f:
        f.write(data)


def load(path):
    with open(path, "rb") as f:
        return f.read()


def round_trip(name, data):
    save("in", data)
    ok = huff("compress", "in", "out.huf").returncode == 0
    ok = ok and huff("decompress", "out.huf", "back").returncode == 0
    ok = ok and load("back") == data
    archive = load("out.huf")
    saved = f"{100 * (1 - len(archive) / len(data)):.2f}%" if data else "N/A"
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {len(data)} -> {len(archive)} bytes, saved {saved}")
    return archive


def check(name, condition):
    print(f"{'PASS' if condition else 'FAIL'}  {name}")


check("empty archive is 7 bytes", len(round_trip("empty", b"")) == 7)
check("repeated A has no payload", round_trip("1000 x A", b"A" * 1000) == b"HUF1\n1\n65 1000\n")
banana = round_trip("BANANA", b"BANANA")
check("BANANA bytes match", banana == b"HUF1\n3\n65 3\n66 1\n78 2\n\x9b\x00")
check("ABCD payload is 1B", round_trip("ABCD", b"ABCD").endswith(b"68 1\n\x1b"))
round_trip("all 256 bytes", bytes(range(256)))
check("repetitive is under 6000 bytes", len(round_trip("BANANA x 1000", b"BANANA" * 1000)) < 6000)

damaged = {
    "bad signature": b"XUF1" + banana[4:],
    "missing table line": banana.replace(b"66 1\n", b""),
    "missing last byte": banana[:-1],
}
for name, archive in damaged.items():
    save("bad.huf", archive)
    if os.path.exists("back"):
        os.remove("back")
    result = huff("decompress", "bad.huf", "back")
    check(f"{name} is rejected", result.returncode != 0 and not os.path.exists("back"))