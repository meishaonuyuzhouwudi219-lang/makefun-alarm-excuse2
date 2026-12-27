from pathlib import Path

ENTRY_TEXT = "You slapped me five times yesterday at 6:30, so I entered witness protection and started a quiet new life as a paperweight."


def main() -> None:
    output_dir = Path("/output")
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "entry.txt").write_text(ENTRY_TEXT, encoding="utf-8")


if __name__ == "__main__":
    main()
