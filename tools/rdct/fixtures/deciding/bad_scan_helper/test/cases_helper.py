from pathlib import Path

CASES = []


def case(name):
    def register(fn):
        CASES.append((name, fn))
        return fn
    return register


def leaf(document: str) -> str:
    return Path(document).read_text(encoding="utf-8")


def middle(document: str) -> str:
    return leaf(document)


@case("reads_document")
def reads_document():
    text = middle("docs/guide.md")
    return "identifier" in text
