import os
import shutil

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
DST = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "out"), "entry.png")


def main():
    parent = os.path.dirname(DST)
    os.makedirs(parent or ".", exist_ok=True)
    shutil.copyfile(SRC, DST)


if __name__ == "__main__":
    main()
