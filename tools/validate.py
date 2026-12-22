#!/usr/bin/env python3
"""Validate all ChessAcademy lesson packs and update manifest.json."""

import hashlib
import json
import sys
from pathlib import Path

import chess

ROOT = Path(__file__).resolve().parent.parent
PACKS_DIR = ROOT / "packs"
MANIFEST_PATH = ROOT / "manifest.json"


def require_str(obj: dict, key: str, ctx: str) -> str:
    val = obj.get(key)
    if not isinstance(val, str) or not val.strip():
        raise ValueError(f"{ctx}: '{key}' must be a non-empty string")
    return val


def validate_fen(fen: str, ctx: str) -> chess.Board:
    try:
        board = chess.Board(fen)
    except ValueError as exc:
        raise ValueError(f"{ctx}: invalid FEN '{fen}' ({exc})") from exc
    if not board.is_valid():
        raise ValueError(f"{ctx}: illegal chess position in FEN '{fen}'")
    return board


def validate_lesson(lesson: dict, ctx: str) -> dict:
    lesson_id = require_str(lesson, "id", ctx)
    title = require_str(lesson, "title", ctx)
    summary = require_str(lesson, "summary", ctx)
    l_ctx = f"{ctx} -> lesson '{lesson_id}'"

    # Watch step
    watch = lesson.get("watch")
    if not isinstance(watch, dict):
        raise ValueError(f"{l_ctx}: 'watch' must be an object")
    board = validate_fen(require_str(watch, "fen", f"{l_ctx}.watch"), f"{l_ctx}.watch")
    moves = watch.get("moves")
    if not isinstance(moves, list) or not moves:
        raise ValueError(f"{l_ctx}.watch: 'moves' must be a non-empty list")
    for idx, step in enumerate(moves, 1):
        if not isinstance(step, dict):
            raise ValueError(f"{l_ctx}.watch.moves[{idx}]: must be an object")
        san = require_str(step, "move", f"{l_ctx}.watch.moves[{idx}]")
        require_str(step, "coach", f"{l_ctx}.watch.moves[{idx}]")
        try:
            move = board.parse_san(san)
        except ValueError as exc:
            raise ValueError(
                f"{l_ctx}.watch.moves[{idx}]: illegal move '{san}' ({exc})"
            ) from exc
        board.push(move)

    # Try puzzles
    puzzles = lesson.get("try")
    if not isinstance(puzzles, list) or not puzzles:
        raise ValueError(f"{l_ctx}: 'try' must be a non-empty list")
    for idx, puzzle in enumerate(puzzles, 1):
        p_ctx = f"{l_ctx}.try[{idx}]"
        if not isinstance(puzzle, dict):
            raise ValueError(f"{p_ctx}: must be an object")
        fen = require_str(puzzle, "fen", p_ctx)
        require_str(puzzle, "prompt", p_ctx)
        require_str(puzzle, "hint", p_ctx)

        sol = puzzle.get("solution")
        if not isinstance(sol, list) or not sol:
            raise ValueError(f"{p_ctx}: 'solution' must be a non-empty list")
        p_board = validate_fen(fen, p_ctx)
        first_sol_move = None
        for m_idx, san in enumerate(sol, 1):
            if not isinstance(san, str) or not san.strip():
                raise ValueError(f"{p_ctx}.solution[{m_idx}]: must be a move string")
            try:
                move = p_board.parse_san(san)
            except ValueError as exc:
                raise ValueError(
                    f"{p_ctx}.solution[{m_idx}]: illegal move '{san}' ({exc})"
                ) from exc
            if m_idx == 1:
                first_sol_move = move
            p_board.push(move)

        wrong = puzzle.get("wrongMoves")
        if not isinstance(wrong, dict) or not wrong:
            raise ValueError(f"{p_ctx}: 'wrongMoves' must be a non-empty object")
        for wrong_san, feedback in wrong.items():
            if not isinstance(feedback, str) or not feedback.strip():
                raise ValueError(f"{p_ctx}.wrongMoves['{wrong_san}']: feedback required")
            w_board = chess.Board(fen)
            try:
                w_move = w_board.parse_san(wrong_san)
            except ValueError as exc:
                raise ValueError(
                    f"{p_ctx}.wrongMoves['{wrong_san}']: illegal move ({exc})"
                ) from exc
            if w_move == first_sol_move:
                raise ValueError(
                    f"{p_ctx}.wrongMoves['{wrong_san}']: matches the solution move"
                )

    # Quiz questions
    quiz = lesson.get("quiz")
    if not isinstance(quiz, list) or not quiz:
        raise ValueError(f"{l_ctx}: 'quiz' must be a non-empty list")
    for idx, q in enumerate(quiz, 1):
        q_ctx = f"{l_ctx}.quiz[{idx}]"
        if not isinstance(q, dict):
            raise ValueError(f"{q_ctx}: must be an object")
        require_str(q, "question", q_ctx)
        require_str(q, "explanation", q_ctx)
        options = q.get("options")
        if not isinstance(options, list) or len(options) < 2:
            raise ValueError(f"{q_ctx}: 'options' must have at least 2 items")
        if not all(isinstance(opt, str) and opt.strip() for opt in options):
            raise ValueError(f"{q_ctx}: all options must be non-empty strings")
        correct = q.get("correctIndex")
        if not isinstance(correct, int) or isinstance(correct, bool) or not (0 <= correct < len(options)):
            raise ValueError(f"{q_ctx}: 'correctIndex' out of range")

    return {"id": lesson_id, "title": title, "summary": summary}


def validate_pack(path: Path) -> dict:
    raw = path.read_bytes()
    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"{path.name}: invalid JSON ({exc})") from exc

    if not isinstance(data, dict):
        raise ValueError(f"{path.name}: top-level JSON must be an object")
    if data.get("schema") != 1:
        raise ValueError(f"{path.name}: 'schema' must be 1")

    pack_id = require_str(data, "id", path.name)
    if pack_id != path.stem:
        raise ValueError(f"{path.name}: 'id' ('{pack_id}') must match filename stem '{path.stem}'")
    title = require_str(data, "title", path.name)
    level = require_str(data, "level", path.name)
    description = require_str(data, "description", path.name)

    lessons = data.get("lessons")
    if not isinstance(lessons, list) or not lessons:
        raise ValueError(f"{path.name}: 'lessons' must be a non-empty list")

    seen_lessons: set[str] = set()
    lesson_summaries = []
    for lesson in lessons:
        if not isinstance(lesson, dict):
            raise ValueError(f"{path.name}: every lesson must be an object")
        summary = validate_lesson(lesson, path.name)
        if summary["id"] in seen_lessons:
            raise ValueError(f"{path.name}: duplicate lesson id '{summary['id']}'")
        seen_lessons.add(summary["id"])
        lesson_summaries.append(summary)

    return {
        "id": pack_id,
        "title": title,
        "level": level,
        "description": description,
        "file": f"packs/{path.name}",
        "lessonCount": len(lesson_summaries),
        "lessons": lesson_summaries,
        "size": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def main() -> int:
    if not PACKS_DIR.is_dir():
        print("Error: packs/ directory not found", file=sys.stderr)
        return 1

    pack_files = sorted(PACKS_DIR.glob("*.json"))
    if not pack_files:
        print("Error: no pack JSON files found in packs/", file=sys.stderr)
        return 1

    manifest_packs = []
    seen_packs: set[str] = set()
    for pack_file in pack_files:
        try:
            entry = validate_pack(pack_file)
        except ValueError as err:
            print(f"Validation failed: {err}", file=sys.stderr)
            return 1
        if entry["id"] in seen_packs:
            print(f"Validation failed: duplicate pack id '{entry['id']}'", file=sys.stderr)
            return 1
        seen_packs.add(entry["id"])
        manifest_packs.append(entry)
        print(f"OK  {entry['file']} ({entry['lessonCount']} lessons, {entry['size']} bytes)")

    manifest = {"schema": 1, "packs": manifest_packs}
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Updated {MANIFEST_PATH.name} ({len(manifest_packs)} pack(s)).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
