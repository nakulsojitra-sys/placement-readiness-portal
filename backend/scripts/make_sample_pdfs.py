from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SAMPLE_DIR = ROOT / "sample_data"


def main() -> None:
    try:
        import fitz
    except ImportError as exc:
        raise SystemExit("Install backend requirements first: pip install -r backend/requirements.txt") from exc

    for source in SAMPLE_DIR.glob("*.txt"):
        target = source.with_suffix(".pdf")
        document = fitz.open()
        page = document.new_page()
        rect = fitz.Rect(56, 56, 540, 780)
        text = source.read_text(encoding="utf-8")
        page.insert_textbox(rect, text, fontsize=10, fontname="helv", align=0)
        document.save(target)
        document.close()
        print(f"Created {target}")


if __name__ == "__main__":
    main()
