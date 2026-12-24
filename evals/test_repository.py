import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
LINK = re.compile(r"\[[^]]+\]\(([^)]+)\)")
SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
FENCE = re.compile(r"^```")
FOLDED = {">", ">-", "|", "|-"}


def markdown_outside_fences(text):
    lines, in_fence = [], False
    for line in text.splitlines():
        if FENCE.match(line.strip()):
            in_fence = not in_fence
            continue
        if not in_fence:
            lines.append(line)
    return "\n".join(lines)


def parse_frontmatter(text):
    if not text.startswith("---\n"):
        raise AssertionError("frontmatter must open with ---")
    rest = text[4:]
    end = rest.find("\n---\n")
    if end < 0:
        raise AssertionError("frontmatter must close with ---")

    data = {}
    lines = rest[:end].splitlines()
    i = 0
    current_map = None
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if line.startswith("  ") and current_map is not None:
            nested = line.strip()
            if ":" not in nested:
                raise AssertionError("invalid nested frontmatter line: %s" % line)
            key, value = nested.split(":", 1)
            data[current_map][key.strip()] = value.strip()
            i += 1
            continue
        if ":" not in line:
            raise AssertionError("invalid frontmatter line: %s" % line)
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if value in FOLDED:
            folded = []
            i += 1
            while i < len(lines) and (lines[i].startswith("  ") or not lines[i].strip()):
                folded.append(lines[i].strip())
                i += 1
            data[key] = " ".join(part for part in folded if part)
            current_map = None
            continue
        if value == "":
            data[key] = {}
            current_map = key
            i += 1
            continue
        data[key] = value
        current_map = None
        i += 1
    return data


class RepositoryTests(unittest.TestCase):
    def test_plugin_manifest(self):
        path = ROOT / ".claude-plugin" / "plugin.json"
        self.assertTrue(path.is_file())
        manifest = json.loads(path.read_text(encoding="utf-8"))
        for field in ("name", "description", "version", "license", "homepage", "repository"):
            with self.subTest(field=field):
                value = manifest.get(field)
                self.assertIsInstance(value, str)
                self.assertTrue(value.strip())
        self.assertEqual(manifest["name"], "ruling")
        self.assertEqual(manifest["license"], "MIT")
        self.assertIsInstance(manifest.get("author"), dict)
        self.assertTrue(str(manifest["author"].get("name", "")).strip())

    def test_skill_frontmatter(self):
        skills = sorted(SKILLS.glob("*/SKILL.md"))
        self.assertTrue(skills)
        for path in skills:
            with self.subTest(skill=path.parent.name):
                data = parse_frontmatter(path.read_text(encoding="utf-8"))
                self.assertEqual(data.get("name"), path.parent.name)
                self.assertTrue(str(data.get("description", "")).strip())
                self.assertEqual(data.get("license"), "MIT")
                metadata = data.get("metadata")
                self.assertIsInstance(metadata, dict)
                for field in ("author", "homepage", "mcp_server", "registry_id"):
                    self.assertTrue(str(metadata.get(field, "")).strip(), field)

    def test_readme_matches_skill_metadata(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("https://ruling.so/mcp", readme)
        self.assertIn("so.ruling/ruling", readme)
        self.assertIn("npx skills add sohaibt/ruling-skill", readme)

    def test_relative_markdown_links_exist(self):
        files = [ROOT / "README.md", *sorted(SKILLS.glob("*/SKILL.md"))]
        for path in files:
            relative = path.relative_to(ROOT).as_posix()
            text = markdown_outside_fences(path.read_text(encoding="utf-8"))
            for target in LINK.findall(text):
                if SCHEME.match(target) or target.startswith("#"):
                    continue
                clean = target.split("#", 1)[0]
                if not clean:
                    continue
                with self.subTest(document=relative, target=target):
                    self.assertTrue(
                        path.parent.joinpath(clean).exists(),
                        "%s -> %s" % (relative, target),
                    )

    def test_ds_store_is_untracked(self):
        tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
        names = [name.decode() for name in tracked.split(b"\0") if name]
        self.assertFalse(any(Path(name).name == ".DS_Store" for name in names))


if __name__ == "__main__":
    unittest.main()
