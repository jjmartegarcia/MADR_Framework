"""Document loading utilities for various file formats."""

from pathlib import Path
from typing import Optional
import re


class DocumentLoader:
    """Loads documents from various file formats."""

    def __init__(self):
        """Initialize document loader."""
        self.supported_formats = ['.md', '.txt', '.pdf', '.docx']

    def load(self, filepath: Path) -> str:
        """
        Load document content from file.

        Args:
            filepath: Path to document file

        Returns:
            Document content as string

        Raises:
            ValueError: If file format is not supported
            FileNotFoundError: If file doesn't exist
        """
        filepath = Path(filepath)

        if not filepath.exists():
            raise FileNotFoundError(f"Document not found: {filepath}")

        suffix = filepath.suffix.lower()

        if suffix == '.md' or suffix == '.txt':
            return self._load_text(filepath)
        elif suffix == '.pdf':
            return self._load_pdf(filepath)
        elif suffix == '.docx':
            return self._load_docx(filepath)
        else:
            raise ValueError(f"Unsupported file format: {suffix}")

    def _load_text(self, filepath: Path) -> str:
        """Load plain text or markdown file."""
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()

    def _load_pdf(self, filepath: Path) -> str:
        """
        Load PDF file.

        Note: Requires pypdf or similar library.
        This is a placeholder implementation.
        """
        try:
            import pypdf
        except ImportError:
            raise ImportError(
                "PDF support requires 'pypdf' library. "
                "Install with: pip install pypdf"
            )

        text = []
        with open(filepath, 'rb') as f:
            pdf_reader = pypdf.PdfReader(f)
            for page in pdf_reader.pages:
                text.append(page.extract_text())

        return '\n'.join(text)

    def _load_docx(self, filepath: Path) -> str:
        """
        Load DOCX file.

        Note: Requires python-docx library.
        This is a placeholder implementation.
        """
        try:
            from docx import Document
        except ImportError:
            raise ImportError(
                "DOCX support requires 'python-docx' library. "
                "Install with: pip install python-docx"
            )

        doc = Document(filepath)
        return '\n'.join([paragraph.text for paragraph in doc.paragraphs])


class DocumentSplitter:
    """Splits documents into chapters based on various methods."""

    def __init__(self, method: str = "heading_based", heading_levels: list = None,
                 min_chapter_length: int = 500, max_chapter_length: int = 10000):
        """
        Initialize document splitter.

        Args:
            method: Splitting method (heading_based, llm_based, manual)
            heading_levels: List of heading levels to split on (e.g., [1, 2] for H1 and H2)
            min_chapter_length: Minimum characters per chapter
            max_chapter_length: Maximum characters per chapter
        """
        self.method = method
        self.heading_levels = heading_levels or [1, 2]
        self.min_chapter_length = min_chapter_length
        self.max_chapter_length = max_chapter_length

    def split(self, content: str) -> list[dict]:
        """
        Split document into chapters.

        Args:
            content: Full document content

        Returns:
            List of chapter dictionaries with 'title', 'content', 'number' keys
        """
        if self.method == "heading_based":
            return self._split_by_headings(content)
        elif self.method == "llm_based":
            return self._split_by_llm(content)
        elif self.method == "manual":
            return self._split_manually(content)
        else:
            raise ValueError(f"Unknown splitting method: {self.method}")

    def _split_by_headings(self, content: str) -> list[dict]:
        """Split document based on markdown headings."""
        # Create regex pattern for specified heading levels
        # e.g., for levels [1, 2]: ^#{1,2}\s+(.+)$
        max_level = max(self.heading_levels)
        min_level = min(self.heading_levels)
        pattern = rf'^#{{{min_level},{max_level}}}\s+(.+)$'

        chapters = []
        current_chapter = {'title': 'Introduction', 'content': '', 'number': 0}
        chapter_number = 0

        lines = content.split('\n')
        for line in lines:
            match = re.match(pattern, line, re.MULTILINE)
            if match:
                # Save previous chapter if it has content
                if current_chapter['content'].strip():
                    chapters.append(current_chapter)

                # Start new chapter
                chapter_number += 1
                current_chapter = {
                    'title': match.group(1).strip(),
                    'content': line + '\n',
                    'number': chapter_number
                }
            else:
                # Add line to current chapter
                current_chapter['content'] += line + '\n'

        # Add last chapter
        if current_chapter['content'].strip():
            chapters.append(current_chapter)

        # Merge chapters that are too small
        chapters = self._merge_small_chapters(chapters)

        # Split chapters that are too large
        chapters = self._split_large_chapters(chapters)

        return chapters

    def _merge_small_chapters(self, chapters: list[dict]) -> list[dict]:
        """Merge chapters smaller than min_chapter_length."""
        if not chapters:
            return chapters

        merged = []
        i = 0
        while i < len(chapters):
            current = chapters[i]

            # If chapter is too small and not the last one, merge with next
            while (len(current['content']) < self.min_chapter_length and
                   i + 1 < len(chapters)):
                next_chapter = chapters[i + 1]
                current['content'] += '\n' + next_chapter['content']
                current['title'] += f" & {next_chapter['title']}"
                i += 1

            merged.append(current)
            i += 1

        # Renumber chapters
        for idx, chapter in enumerate(merged, 1):
            chapter['number'] = idx

        return merged

    def _split_large_chapters(self, chapters: list[dict]) -> list[dict]:
        """Split chapters larger than max_chapter_length."""
        result = []

        for chapter in chapters:
            if len(chapter['content']) <= self.max_chapter_length:
                result.append(chapter)
            else:
                # Split by paragraphs
                paragraphs = chapter['content'].split('\n\n')
                current_content = chapter['content'][:chapter['content'].index('\n') + 1]  # Keep title
                part_num = 1

                for para in paragraphs[1:]:  # Skip first (title)
                    if len(current_content) + len(para) > self.max_chapter_length:
                        # Save current part
                        result.append({
                            'title': f"{chapter['title']} (Part {part_num})",
                            'content': current_content,
                            'number': chapter['number']
                        })
                        current_content = para + '\n\n'
                        part_num += 1
                    else:
                        current_content += para + '\n\n'

                # Add last part
                if current_content.strip():
                    result.append({
                        'title': f"{chapter['title']} (Part {part_num})" if part_num > 1 else chapter['title'],
                        'content': current_content,
                        'number': chapter['number']
                    })

        # Renumber chapters
        for idx, chapter in enumerate(result, 1):
            chapter['number'] = idx

        return result

    def _split_by_llm(self, content: str) -> list[dict]:
        """
        Split document using LLM-based analysis.

        This is a placeholder for future implementation.
        """
        raise NotImplementedError("LLM-based splitting not yet implemented")

    def _split_manually(self, content: str) -> list[dict]:
        """
        Manual splitting using explicit markers.

        Looks for markers like: <!--CHAPTER: Title-->
        """
        chapters = []
        chapter_pattern = r'<!--CHAPTER:\s*(.+?)-->'

        matches = list(re.finditer(chapter_pattern, content))

        if not matches:
            # No markers found, treat as single chapter
            return [{
                'title': 'Full Document',
                'content': content,
                'number': 1
            }]

        for i, match in enumerate(matches):
            title = match.group(1).strip()
            start = match.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(content)

            chapter_content = content[start:end].strip()

            chapters.append({
                'title': title,
                'content': chapter_content,
                'number': i + 1
            })

        return chapters

    def save_chapters(self, chapters: list[dict], output_dir: Path) -> list[Path]:
        """
        Save chapters to separate files.

        Args:
            chapters: List of chapter dictionaries
            output_dir: Directory to save chapters

        Returns:
            List of paths to saved chapter files
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        saved_paths = []

        for chapter in chapters:
            # Create filename
            filename = f"chapter_{chapter['number']:02d}.md"
            filepath = output_dir / filename

            # Write chapter
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"# {chapter['title']}\n\n")
                f.write(chapter['content'])

            saved_paths.append(filepath)

        return saved_paths
