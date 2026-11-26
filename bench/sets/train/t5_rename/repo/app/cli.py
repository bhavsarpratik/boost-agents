import json
import sys

from app.plugins import dispatch


def main(argv):
    cmd, *rest = argv
    args = [int(a) for a in rest]
    print(json.dumps(dispatch(cmd, *args)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
