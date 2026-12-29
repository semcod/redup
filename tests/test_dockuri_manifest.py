from __future__ import annotations

import importlib
import json
import re
import sys
import unittest
from collections.abc import Callable
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"
MANIFEST_PATH = SRC_ROOT / "dockuri.json"
EXPECTED_SCHEMA = "wellmanifest.dockuri/manifest/v1"
EXPECTED_APP = "semcod-redup"
EXPECTED_VERSION = "1.0.0"
EXPECTED_REPOSITORY = "https://github.com/semcod/redup"
EXPECTED_AUTHORITY = "catalog_only_no_execution_grant"
ALLOWED_EFFECTS = frozenset({"pure", "read"})
EXPECTED_URI_PREFIX = "proc://semcod-redup/"
CLOSED_PRIMITIVE_TYPES = frozenset({"string", "integer", "number", "boolean", "null"})


def _load_manifest() -> dict[str, Any]:
    raw = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise TypeError("Manifest root must be a JSON object")
    return raw


def _resolve_runtime_ref(runtime_ref: str) -> Callable[..., Any]:
    src_str = str(SRC_ROOT)
    if src_str not in sys.path:
        sys.path.insert(0, src_str)
    rel_path, symbol_name = runtime_ref.split(":", maxsplit=1)
    prefix = "src/"
    if not rel_path.startswith(prefix):
        raise ValueError(f"Unexpected runtime ref root: {runtime_ref}")
    module_path = rel_path[len(prefix) :]
    if module_path.endswith("/__init__.py"):
        module_path = module_path[: -len("/__init__.py")]
    elif module_path.endswith(".py"):
        module_path = module_path[:-3]
    module = importlib.import_module(module_path.replace("/", "."))
    target = getattr(module, symbol_name)
    if not callable(target):
        raise TypeError(f"Runtime ref is not callable: {runtime_ref}")
    return target


def _assert_schema_closed(schema: Any, path: str = "$") -> None:
    if not isinstance(schema, dict):
        raise AssertionError(f"{path}: schema must be an object")
    if "anyOf" in schema:
        branches = schema["anyOf"]
        if not isinstance(branches, list) or not branches:
            raise AssertionError(f"{path}: anyOf must be a non-empty list")
        for idx, branch in enumerate(branches):
            _assert_schema_closed(branch, f"{path}.anyOf[{idx}]")
        return
    schema_type = schema.get("type")
    if schema_type == "object":
        if schema.get("additionalProperties") is not False:
            raise AssertionError(f"{path}: object schema must set additionalProperties=false")
        props = schema.get("properties")
        if not isinstance(props, dict):
            raise AssertionError(f"{path}: object schema must declare properties")
        for name, prop_schema in props.items():
            _assert_schema_closed(prop_schema, f"{path}.properties.{name}")
        return
    if schema_type == "array":
        if "items" not in schema:
            raise AssertionError(f"{path}: array schema must declare items")
        _assert_schema_closed(schema["items"], f"{path}.items")
        return
    if schema_type not in CLOSED_PRIMITIVE_TYPES:
        raise AssertionError(f"{path}: unsupported or unclosed schema type {schema_type!r}")


def _validate_against_schema(value: Any, schema: dict[str, Any], path: str = "$") -> None:
    if "anyOf" in schema:
        errors: list[str] = []
        for branch in schema["anyOf"]:
            try:
                _validate_against_schema(value, branch, path)
                return
            except AssertionError as exc:
                errors.append(str(exc))
        raise AssertionError(f"{path}: value {value!r} matched no anyOf branch: {errors}")
    schema_type = schema.get("type")
    if schema_type == "null":
        if value is not None:
            raise AssertionError(f"{path}: expected null, got {value!r}")
        return
    if schema_type == "string":
        if not isinstance(value, str):
            raise AssertionError(f"{path}: expected string, got {type(value).__name__}")
        if "minLength" in schema and len(value) < schema["minLength"]:
            raise AssertionError(f"{path}: string shorter than minLength {schema['minLength']}")
        if "pattern" in schema and not re.fullmatch(schema["pattern"], value):
            raise AssertionError(f"{path}: value {value!r} does not match pattern {schema['pattern']!r}")
        return
    if schema_type == "array":
        if not isinstance(value, list):
            raise AssertionError(f"{path}: expected array, got {type(value).__name__}")
        for idx, item in enumerate(value):
            _validate_against_schema(item, schema["items"], f"{path}[{idx}]")
        return
    raise AssertionError(f"{path}: unsupported schema type {schema_type!r}")


class DockuriManifestTests(unittest.TestCase):
    def test_manifest_structure_and_closed_output_schemas(self) -> None:
        manifest = _load_manifest()
        self.assertEqual(manifest["schema"], EXPECTED_SCHEMA)
        self.assertEqual(manifest["app"], EXPECTED_APP)
        self.assertEqual(manifest["version"], EXPECTED_VERSION)
        self.assertEqual(manifest["repository"], EXPECTED_REPOSITORY)
        self.assertEqual(manifest["authority"], EXPECTED_AUTHORITY)
        self.assertIs(manifest["grants_execution_authority"], False)

        operations = manifest["operations"]
        self.assertIsInstance(operations, list)
        self.assertEqual(len(operations), 6)

        seen_ids: set[str] = set()
        seen_uris: set[str] = set()
        for op in operations:
            op_id = op["id"]
            uri = op["uri"]
            self.assertNotIn(op_id, seen_ids)
            seen_ids.add(op_id)
            self.assertTrue(uri.startswith(EXPECTED_URI_PREFIX) and uri.endswith("/v1"))
            self.assertNotIn(uri, seen_uris)
            seen_uris.add(uri)
            self.assertTrue(op["effects"])
            self.assertTrue(set(op["effects"]).issubset(ALLOWED_EFFECTS))
            rel_path, symbol_name = op["runtimeRef"].split(":", maxsplit=1)
            self.assertTrue((REPO_ROOT / rel_path).is_file())
            self.assertTrue(symbol_name)
            self.assertEqual(op["inputSchema"]["type"], "object")
            self.assertIs(op["inputSchema"]["additionalProperties"], False)
            _assert_schema_closed(op["outputSchema"], f"{op_id}.outputSchema")

    def test_runtime_refs_resolve_and_validate_live_outputs(self) -> None:
        manifest = _load_manifest()
        by_id = {op["id"]: _resolve_runtime_ref(op["runtimeRef"]) for op in manifest["operations"]}
        schemas = {op["id"]: op["outputSchema"] for op in manifest["operations"]}

        h_exact = by_id["hash_code_block"]("def f(x):\n    return x + 1\n")
        _validate_against_schema(h_exact, schemas["hash_code_block"])

        h_struct = by_id["hash_code_block_structural"]("def f(x):\n    return x + 1\n")
        _validate_against_schema(h_struct, schemas["hash_code_block_structural"])

        norm_ast = by_id["normalize_ast_text"]("def f(x):\n    return x + 1\n")
        _validate_against_schema(norm_ast, schemas["normalize_ast_text"])

        exts_list = by_id["normalize_extensions"](["py", ".js"])
        exts_none = by_id["normalize_extensions"](None)
        _validate_against_schema(exts_list, schemas["normalize_extensions"])
        _validate_against_schema(exts_none, schemas["normalize_extensions"])

        toml_sample = by_id["render_sample_redup_toml"]()
        _validate_against_schema(toml_sample, schemas["render_sample_redup_toml"])

        default_fn = by_id["get_default_report_filename"]("json")
        _validate_against_schema(default_fn, schemas["get_default_report_filename"])

    def test_output_schema_validator_rejects_invalid_payloads(self) -> None:
        manifest = _load_manifest()
        schemas = {op["id"]: op["outputSchema"] for op in manifest["operations"]}

        with self.assertRaisesRegex(AssertionError, "does not match pattern"):
            _validate_against_schema("not-hex", schemas["hash_code_block"])

        with self.assertRaisesRegex(AssertionError, "does not match pattern"):
            _validate_against_schema("1234", schemas["hash_code_block_structural"])

        with self.assertRaisesRegex(AssertionError, "expected string"):
            _validate_against_schema(42, schemas["normalize_ast_text"])

        with self.assertRaisesRegex(AssertionError, "matched no anyOf branch"):
            _validate_against_schema([""], schemas["normalize_extensions"])

        with self.assertRaisesRegex(AssertionError, "shorter than minLength"):
            _validate_against_schema("", schemas["render_sample_redup_toml"])

        with self.assertRaisesRegex(AssertionError, "expected string"):
            _validate_against_schema(None, schemas["get_default_report_filename"])


if __name__ == "__main__":
    unittest.main()
