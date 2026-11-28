import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from convert_handbook import (
    DocumentParser,
    MarkdownRenderer,
    Node,
    PrivacyConfig,
    Section,
    load_privacy_config,
)


def render(html, tmp_path):
    parser = DocumentParser()
    parser.feed(html)
    parser.close()
    section = Section(Node("h2"), "Example", None, "", [], 0)
    privacy = PrivacyConfig(
        private_markers=("example-project",),
        context_markers=("ExampleEntity",),
        revision_prefix="Example Project",
        revision_filename="example-revision.md",
        svg_label="Example project diagram",
    )
    renderer = MarkdownRenderer(tmp_path, "", {}, [], [], parser.root, privacy)
    result = renderer.render_sequence(parser.root.children, "docs/example.md", section)
    return result, [content for _, content in renderer.private_excerpts]


def test_personal_revision_card_is_private_without_marker_words(tmp_path):
    result, excerpts = render(
        """
        <article class="rev60-card" data-block="b1">
          <h3>Personal example</h3><p>Details of private work.</p>
        </article>
        <article class="rev60-card" data-block="b2">
          <h3>Public question</h3><p>General technical answer.</p>
        </article>
        """,
        tmp_path,
    )

    assert "Details of private work." not in result
    assert "General technical answer." in result
    assert any("Details of private work." in excerpt for excerpt in excerpts)


def test_private_section_references_are_routed_from_lists_and_tables(tmp_path):
    result, excerpts = render(
        """
        <ul><li>Private example in §12.3.</li><li>Public example in §12.7.</li></ul>
        <table>
          <tr><th>Topic</th><th>Reference</th></tr>
          <tr><td>Personal story</td><td>§12.5</td></tr>
          <tr><td>Public lab</td><td>§12.7</td></tr>
        </table>
        """,
        tmp_path,
    )

    assert "Private example" not in result
    assert "Personal story" not in result
    assert "Public example" in result
    assert "Public lab" in result
    assert any("Private example" in excerpt for excerpt in excerpts)
    assert any("Personal story" in excerpt for excerpt in excerpts)


def test_generic_migration_advice_remains_public(tmp_path):
    result, excerpts = render(
        "<p>A destructive migration runs before old replicas stop.</p>", tmp_path
    )

    assert "A destructive migration runs" in result
    assert not excerpts


def test_project_context_comes_from_private_configuration(tmp_path):
    result, excerpts = render(
        "<ul><li>Private ExampleEntity detail.</li><li>Public example.</li></ul>",
        tmp_path,
    )

    assert "ExampleEntity" not in result
    assert "Public example." in result
    assert any("ExampleEntity" in excerpt for excerpt in excerpts)


def test_missing_or_incomplete_private_configuration_is_rejected(tmp_path):
    path = tmp_path / "privacy.json"
    with pytest.raises(FileNotFoundError):
        load_privacy_config(path)

    path.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="private_markers"):
        load_privacy_config(path)
