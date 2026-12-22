# ChessAcademy Content Pack Schema (v1)

Each pack is a single JSON file placed inside `packs/` (for example, `packs/intermediate-1.json`). After adding or editing a pack, run `python tools/validate.py` to verify all chess positions, moves, and fields, and to update `manifest.json`.

## Pack Structure

```json
{
  "schema": 1,
  "id": "intermediate-1",
  "title": "Intermediate Tactics I",
  "level": "Intermediate",
  "description": "Short 1-2 sentence pack summary.",
  "lessons": [ ... ]
}
```

| Field | Type | Notes |
| --- | --- | --- |
| `schema` | `integer` | Must be `1`. |
| `id` | `string` | Lowercase slug matching the filename (`packs/<id>.json`). |
| `title` | `string` | Human-readable pack title. |
| `level` | `string` | Difficulty label (`Beginner`, `Intermediate`, `Advanced`). |
| `description` | `string` | Concise summary shown in the catalog. |
| `lessons` | `array` | Non-empty list of lesson objects. |

## Lesson Structure

Each item in `lessons` contains:

- `id` (`string`): Unique slug within the pack.
- `title` (`string`): Lesson title.
- `summary` (`string`): Brief description of the tactical theme.
- `watch` (`object`): Guided demonstration sequence.
  - `fen` (`string`): Legal starting FEN.
  - `moves` (`array`): Non-empty list of `{ "move": "<SAN>", "coach": "<text>" }`. Every `move` must be legal in sequence from `watch.fen`.
- `try` (`array`): Interactive puzzles (recommended 3 per lesson).
  - `fen` (`string`): Legal puzzle starting FEN.
  - `prompt` (`string`): Short instruction for the learner.
  - `solution` (`array`): Non-empty list of legal SAN moves (alternating sides when multi-ply, e.g. `["Qxd8+", "Qxd8", "Rxd8#"]`).
  - `hint` (`string`): Helpful nudge without giving away the exact move.
  - `wrongMoves` (`object`): Map of plausible legal wrong SAN moves (`{ "<SAN>": "<coach feedback>" }`). Each key must be a legal move from `fen` and must not equal `solution[0]`.
- `quiz` (`array`): Multiple-choice comprehension checks (recommended 3 per lesson).
  - `question` (`string`): Question prompt.
  - `options` (`array`): At least 2 answer choices.
  - `correctIndex` (`integer`): 0-based index into `options`.
  - `explanation` (`string`): Short explanation shown after answering.

## Manifest Format (`manifest.json`)

`manifest.json` is auto-maintained by `tools/validate.py`:

```json
{
  "schema": 1,
  "packs": [
    {
      "id": "intermediate-1",
      "title": "Intermediate Tactics I",
      "level": "Intermediate",
      "description": "...",
      "file": "packs/intermediate-1.json",
      "lessonCount": 3,
      "lessons": [
        { "id": "pins", "title": "Absolute & Relative Pins", "summary": "..." }
      ],
      "size": 7824,
      "sha256": "..."
    }
  ]
}
```
