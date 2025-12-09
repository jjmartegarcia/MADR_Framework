"""Tests for DocumentLoader and DocumentSplitter."""

import pytest
from pathlib import Path
from src.utils.document_loader import DocumentLoader, DocumentSplitter


class TestDocumentLoader:
    """Test suite for DocumentLoader."""

    def test_load_markdown(self, tmp_path):
        """Test loading markdown file."""
        # Create test file
        test_file = tmp_path / "test.md"
        test_content = "# Test Document\n\nThis is a test."
        test_file.write_text(test_content, encoding='utf-8')

        loader = DocumentLoader()
        content = loader.load(test_file)

        assert content == test_content

    def test_load_text(self, tmp_path):
        """Test loading plain text file."""
        test_file = tmp_path / "test.txt"
        test_content = "Plain text content"
        test_file.write_text(test_content, encoding='utf-8')

        loader = DocumentLoader()
        content = loader.load(test_file)

        assert content == test_content

    def test_unsupported_format(self, tmp_path):
        """Test error handling for unsupported file format."""
        test_file = tmp_path / "test.xyz"
        test_file.write_text("content", encoding='utf-8')

        loader = DocumentLoader()

        with pytest.raises(ValueError):
            loader.load(test_file)

    def test_file_not_found(self):
        """Test error handling for missing file."""
        loader = DocumentLoader()

        with pytest.raises(FileNotFoundError):
            loader.load(Path("nonexistent.md"))


class TestDocumentSplitter:
    """Test suite for DocumentSplitter."""

    def test_split_by_headings(self):
        """Test splitting document by markdown headings."""
        content = """# Chapter 1

This is chapter 1 content.

## Section 1.1

More content here.

# Chapter 2

This is chapter 2 content.

# Chapter 3

This is chapter 3 content."""

        splitter = DocumentSplitter(method="heading_based", heading_levels=[1])
        chapters = splitter.split(content)

        assert len(chapters) == 3
        assert chapters[0]['title'] == 'Chapter 1'
        assert chapters[1]['title'] == 'Chapter 2'
        assert chapters[2]['title'] == 'Chapter 3'

    def test_split_with_multiple_heading_levels(self):
        """Test splitting with multiple heading levels."""
        content = """# Chapter 1

Content.

## Subchapter 1.1

More content.

## Subchapter 1.2

Even more content."""

        splitter = DocumentSplitter(method="heading_based", heading_levels=[1, 2])
        chapters = splitter.split(content)

        # Should split on both H1 and H2
        assert len(chapters) >= 2

    def test_merge_small_chapters(self):
        """Test merging chapters that are too small."""
        content = """# Chapter 1

Short.

# Chapter 2

Also short.

# Chapter 3

""" + "A" * 1000  # Long chapter

        splitter = DocumentSplitter(
            method="heading_based",
            heading_levels=[1],
            min_chapter_length=500
        )
        chapters = splitter.split(content)

        # First two chapters should be merged
        assert len(chapters) <= 2

    def test_save_chapters(self, tmp_path):
        """Test saving chapters to files."""
        chapters = [
            {'title': 'Chapter 1', 'content': 'Content 1', 'number': 1},
            {'title': 'Chapter 2', 'content': 'Content 2', 'number': 2}
        ]

        splitter = DocumentSplitter()
        output_dir = tmp_path / "chapters"
        saved_paths = splitter.save_chapters(chapters, output_dir)

        assert len(saved_paths) == 2
        assert saved_paths[0].exists()
        assert saved_paths[1].exists()

        # Check content
        content1 = saved_paths[0].read_text(encoding='utf-8')
        assert 'Chapter 1' in content1
        assert 'Content 1' in content1


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
