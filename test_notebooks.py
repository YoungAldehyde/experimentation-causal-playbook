"""Execute the walkthroughs in clean kernels. Persist only text results."""

from pathlib import Path
import nbformat
from nbclient import NotebookClient


def test_walkthroughs():
    root = Path(__file__).parent
    target = Path("reports/notebooks")
    target.mkdir(parents=True, exist_ok=True)
    for path in sorted((root / "notebooks").glob("*.ipynb")):
        book = nbformat.read(path, as_version=4)
        NotebookClient(
            book, kernel_name="python3", timeout=100, record_timing=False
        ).execute(cwd=str(root))
        for cell in book.cells:
            if cell.cell_type == "code":
                assert cell.outputs and all(
                    o.output_type == "stream" and o.name == "stdout"
                    for o in cell.outputs
                )
        nbformat.write(book, target / path.name)
