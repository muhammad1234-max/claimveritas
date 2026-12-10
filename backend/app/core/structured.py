"""Shared structural strict schema. Original Pydantic bounds still apply locally."""

from copy import deepcopy

from pydantic import BaseModel


def strict_schema(schema: type[BaseModel]) -> dict:
    if not isinstance(schema, type) or not issubclass(schema, BaseModel):
        raise ValueError("A Pydantic response contract is required")
    root = deepcopy(schema.model_json_schema())
    if root.get("type") != "object":
        raise ValueError("Response root must be an object")

    def visit(node):
        if not isinstance(node, dict):
            raise ValueError("Invalid schema node")
        for key in (
            "title",
            "description",
            "default",
            "minimum",
            "maximum",
            "exclusiveMinimum",
            "exclusiveMaximum",
            "minLength",
            "maxLength",
            "minItems",
            "maxItems",
            "pattern",
        ):
            node.pop(key, None)
        if "$ref" in node and not node["$ref"].startswith("#/$defs/"):
            raise ValueError("Only local schema references are allowed")
        if any(k in node for k in ("allOf", "not", "patternProperties")):
            raise ValueError("Unsupported structural schema")
        for value in node.get("$defs", {}).values():
            visit(value)
        for value in node.get("properties", {}).values():
            visit(value)
        if node.get("type") == "object":
            if node.get("additionalProperties") not in (None, False):
                raise ValueError("Open-ended objects are not supported")
            node["additionalProperties"] = False
            node["required"] = list(node.get("properties", {}))
        if "items" in node:
            visit(node["items"])
        for value in node.get("anyOf", []):
            visit(value)

    visit(root)
    return root


def validate_structure(value, node, root=None):
    """Check requested required/closed objects even when Pydantic has defaults.

    Scalar bounds and custom validators remain the original model's responsibility.
    """
    root = node if root is None else root
    if "$ref" in node:
        return validate_structure(value, root["$defs"][node["$ref"].split("/")[-1]], root)
    if "anyOf" in node:
        for branch in node["anyOf"]:
            try:
                validate_structure(value, branch, root)
                return
            except ValueError:
                pass
        raise ValueError("No structural branch matched")
    kind = node.get("type")
    expected = {
        "object": dict,
        "array": list,
        "string": str,
        "integer": int,
        "boolean": bool,
        "null": type(None),
    }
    if kind in expected and type(value) is not expected[kind]:
        raise ValueError("Incorrect JSON type")
    if kind == "object":
        properties = node.get("properties", {})
        if set(value) != set(properties):
            raise ValueError("Required or additional JSON property mismatch")
        for key, child in properties.items():
            validate_structure(value[key], child, root)
    elif kind == "array":
        for item in value:
            validate_structure(item, node["items"], root)
