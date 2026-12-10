"""Validate persisted G3 paths against the same frozen occurrence allowlist used in traversal."""

from fastapi import HTTPException

from app.ingestion.storage import source_records


def present_retrieval(verifier, snapshot, metadata, proof):
    sid = proof["canonical_section_id"]
    if metadata.get("section_id") != sid:
        raise HTTPException(503)
    path = metadata.get("path", [])
    hops = sum(step.get("kind") == "reference" for step in path)
    if len(path) > 128 or hops > 2 or metadata.get("hop_depth") != hops:
        raise HTTPException(503)
    if metadata.get("origin") not in {"initial_search", "reference_hop"}:
        raise HTTPException(503)
    if bool(path) != (metadata["origin"] == "reference_hop"):
        raise HTTPException(503)
    audited = {r["id"]: r for r in source_records(snapshot)["section_references"] if r["verified"]}
    current = metadata.get("seed_section_id") if path else sid
    if current not in verifier.sections:
        raise HTTPException(503)
    public = []
    for step in path:
        start, end = step["from_section_id"], step["to_section_id"]
        if start != current or start not in verifier.sections or end not in verifier.sections:
            raise HTTPException(503)
        kind = step["kind"]
        reference_id = None
        if kind == "containment":
            if verifier.sections[end]["parent_id"] != start:
                raise HTTPException(503)
            label = "contains"
        elif kind == "reference":
            reference_id = step.get("reference_id")
            original = {k: v for k, v in step.items() if k not in {"kind", "reference_id"}}
            if reference_id not in audited or original != audited[reference_id]:
                raise HTTPException(503)
            label = step["mention"]
        else:
            raise HTTPException(503)
        public.append(
            dict(
                from_section_id=start,
                to_section_id=end,
                kind=kind,
                reference_id=reference_id,
                reference_label=label,
                verified=True,
            )
        )
        current = end
    if current != sid or bool(path) != bool(hops):
        raise HTTPException(503)
    return {
        "role": metadata.get("role", "context"),
        "retrieval_method": "reference_hop" if path else "hybrid",
        "retrieval_path": public,
        "retrieval_metadata": metadata,
        "source_provenance": {k: v for k, v in proof.items() if k != "quote"},
    }
