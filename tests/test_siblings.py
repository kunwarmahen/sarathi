"""Asking every program how it is."""


def test_the_programs_are_asked_at_once_and_answer_in_order(monkeypatch):
    """One waiting (a phone that is away) doesn't hold up the rest."""
    import threading

    from sarathi import siblings

    together = threading.Barrier(len(siblings.SIBLINGS), timeout=10)

    def find(sibling, *_a, **_k):
        together.wait()                # breaks unless every one is being asked
        return siblings.Found(sibling)

    monkeypatch.setattr(siblings, "find", find)
    assert [f.sibling for f in siblings.find_all()] == list(siblings.SIBLINGS)
