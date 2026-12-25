"""Write the corpus and its indexes to PostgreSQL, and switch to a new index only when it is whole.

Import, chunking and embedding can each be repeated or interrupted. Finished documents and
finished batches are kept, and the index in use is replaced in one step after validation.
"""

import json
import time
from collections import Counter
from dataclasses import asdict

import numpy
from sqlalchemy import text
from sqlalchemy.engine import Connection, Engine

from ..legal_corpus.extraction import PAGE_BREAK
from ..legal_corpus.sources import CorpusError, read_json
from .chunking import Chunk, ChunkConfig, DocumentChunker
from .corpus import RetrievalCorpus
from .eligibility import citation_key
from .models import fingerprint

LOCK = 7_202_612
PROVISION_COLUMNS = (
    "revision,id,ordinal,parent_id,citation_key,kind,number,heading,path,start_offset,end_offset,"
    "pdf_page,end_page,printed_page,raw_text,text_sha256,language,text_status,ai_use,flags,"
    "indexable,candidate,context,quotable,numerical,user_evidence"
)


class IndexUnavailable(CorpusError):
    """No finished index is active."""


def copy_rows(connection: Connection, table: str, columns: str, rows) -> int:
    count = 0
    cursor = connection.connection.driver_connection.cursor()
    with cursor.copy(f"COPY {table} ({columns}) FROM STDIN") as copy:
        for row in rows:
            copy.write_row(row)
            count += 1
    return count


def lock(connection: Connection) -> None:
    """One writer at a time. The lock ends with the transaction."""
    if not connection.execute(text("SELECT pg_try_advisory_xact_lock(:k)"), {"k": LOCK}).scalar():
        raise CorpusError("Another import or index job is running on this database")


def document_revision(corpus: RetrievalCorpus, document_id: str) -> str:
    """Changes with the file, its text, its split, its notes or the rules for its use."""
    source = corpus.sources[document_id]
    return fingerprint(
        {
            "format": 2,  # Version 1 counted a page break as one character.
            "source": source.model_dump(mode="json"),
            "file": corpus.manifest[document_id]["sha256"],
            "pages": [
                [p["method"], p.get("printed_page"), fingerprint({"t": p["text"]})]
                for p in corpus.pages(document_id)
            ],
            "provisions": [
                [
                    p.model_dump(mode="json"),
                    corpus.eligibility[p.id].as_dict(),
                    corpus.assessed[p.id][1].value,
                    corpus.assessed[p.id][2].value,
                ]
                for p in corpus.by_document[document_id]
            ],
            "notes": [r for r in corpus.note_rows if r["id"].startswith(f"{document_id}>")],
        }
    )


def _write_document(connection, corpus, document_id, revision) -> None:
    source, entry = corpus.sources[document_id], corpus.manifest[document_id]
    pages = corpus.pages(document_id)
    connection.execute(
        text(
            "INSERT INTO corpus_documents VALUES (:revision,:id,:instrument,:sha,:url,:publisher,"
            ":authority,:kind,:pages,:note)"
        ),
        {
            "revision": revision,
            "id": document_id,
            "instrument": source.instrument_id,
            "sha": entry["sha256"],
            "url": source.url,
            "publisher": source.publisher,
            "authority": source.authority_class.value,
            "kind": entry["kind"],
            "pages": len(pages),
            "note": source.note,
        },
    )
    starts, at = [], 0
    for page in pages:
        starts.append(at)
        at += len(page["text"]) + len(PAGE_BREAK)
    copy_rows(
        connection,
        "corpus_pages",
        "revision,page,method,confidence,printed_page,start_offset,raw_text",
        (
            (
                revision,
                p["page"],
                p["method"],
                p.get("confidence"),
                p.get("printed_page"),
                start,
                p["text"],
            )
            for p, start in zip(pages, starts, strict=True)
        ),
    )

    def rows():
        for ordinal, item in enumerate(corpus.by_document[document_id]):
            allowed, use, status = corpus.assessed[item.id]
            yield (
                revision,
                item.id,
                ordinal,
                item.parent_id,
                citation_key(corpus, item),
                item.kind,
                item.number,
                item.heading,
                list(item.path),
                item.start,
                item.end,
                item.pdf_page,
                item.end_page,
                item.printed_page,
                corpus.original(item.id),
                item.text_sha256,
                item.language,
                status.value,
                use.value,
                list(item.flags),
                *allowed.as_dict().values(),
            )

    copy_rows(connection, "corpus_provisions", PROVISION_COLUMNS, rows())
    copy_rows(
        connection,
        "corpus_notes",
        "revision,id,relation,label,amending_instrument,provision_id,pdf_page,start_offset,end_offset",
        (
            (
                revision,
                r["id"],
                r["relation"],
                r["amending_label"],
                r["amending_instrument"],
                r["near_provision"],
                r["pdf_page"],
                r["start"],
                r["end"],
            )
            for r in corpus.note_rows
            if r["id"].startswith(f"{document_id}>")
        ),
    )


def import_corpus(engine: Engine, corpus: RetrievalCorpus) -> dict:
    """Store the dataset. Documents that did not change are not written again."""
    manifest = read_json(corpus.data / "dataset_manifest.json")
    sha = manifest["sha256"]
    started = time.monotonic()
    revisions = {d: document_revision(corpus, d) for d in corpus.by_document}
    with engine.begin() as connection:
        lock(connection)
        known = set(connection.execute(text("SELECT revision FROM corpus_documents")).scalars())
        active = connection.execute(
            text("SELECT active FROM corpus_datasets WHERE sha256=:s"), {"s": sha}
        ).scalar()
        stored = dict(
            connection.execute(
                text("SELECT document_id,revision FROM corpus_dataset_documents WHERE dataset=:s"),
                {"s": sha},
            ).all()
        )
        if active and stored == revisions:
            return {"status": "unchanged", "dataset": sha, "documents_written": 0}
        if active is not None and stored != revisions:
            # The same public files with other local text or rules. Runs on the old rows stay valid.
            raise CorpusError(
                "This dataset is stored with other document revisions. Give the changed dataset "
                "a new version with scripts/legal_corpus.py coverage, then import it."
            )
        new = [d for d in sorted(revisions) if revisions[d] not in known]
        for document in new:
            _write_document(connection, corpus, document, revisions[document])
        name = manifest["dataset"]
        connection.execute(
            text("UPDATE corpus_datasets SET active=false WHERE name=:n AND active"), {"n": name}
        )
        connection.execute(
            text(
                "INSERT INTO corpus_datasets(sha256,name,version,manifest,active) "
                "VALUES (:s,:n,:v,:m,true)"
            ),
            {"s": sha, "n": name, "v": manifest["version"], "m": json.dumps(manifest)},
        )
        _write_dataset(connection, corpus, sha, revisions)
    return {
        "status": "imported",
        "dataset": sha,
        "version": manifest["version"],
        "documents": len(revisions),
        "documents_written": len(new),
        "documents_reused": len(revisions) - len(new),
        "seconds": round(time.monotonic() - started, 1),
    }


def _write_dataset(connection, corpus, sha, revisions) -> None:
    def instruments():
        for item in corpus.instruments.values():
            record = corpus.records.get(item.id, {})
            yield (
                sha,
                item.id,
                item.title,
                item.year,
                item.number or record.get("number"),
                item.type,
                item.role,
                item.territory,
                list(item.domains),
                item.authority,
                item.priority,
                item.amends,
                item.version_status.value,
                corpus.applicability(item.id),
                item.ai_use.value,
                item.decision_date or item.published_date or record.get("printed_date"),
                item.note,
                json.dumps(record.get("amending_instruments", [])),
            )

    copy_rows(
        connection,
        "corpus_instruments",
        "dataset,id,title,year,number,type,role,territory,domains,authority,priority,amends,"
        "version_status,applicability,ai_use,printed_date,note,amending_instruments",
        instruments(),
    )
    ranks: Counter = Counter()
    rows = []
    # The registry lists the preferred copy last, except that a scan never beats a text copy.
    preferred = sorted(
        revisions,
        key=lambda d: (d.endswith("--gazette"), not d.endswith("--sja"), d),
    )
    for document in preferred:
        instrument = corpus.sources[document].instrument_id
        rows.append((sha, document, instrument, revisions[document], ranks[instrument]))
        ranks[instrument] += 1
    copy_rows(
        connection,
        "corpus_dataset_documents",
        "dataset,document_id,instrument_id,revision,copy_rank",
        rows,
    )
    copy_rows(
        connection,
        "corpus_references",
        "dataset,id,relation,source_id,source_instrument,target_id,target_instrument,target_label,"
        "resolution,basis,reference_text,pdf_page,start_offset,end_offset,verification",
        (
            (
                sha,
                e["id"],
                e["relation"],
                e["source_id"],
                e["source_instrument"],
                e["target_provision"],
                e["target_instrument"],
                e["target_label"],
                e["resolution"],
                e["basis"],
                e["text"],
                e["pdf_page"],
                e["start"],
                e["end"],
                e["verification"],
            )
            for e in corpus.edges
        ),
    )
    copy_rows(
        connection,
        "corpus_amendments",
        "dataset,id,relation,amending_instrument,amending_provision,target_instrument,"
        "target_number,target_id,pdf_page,start_offset,end_offset,basis,verification",
        (
            (
                sha,
                o["id"],
                o["relation"],
                o["amending_instrument"],
                o["amending_provision"],
                o["target_instrument"],
                o["target_number"],
                o["target_provision"],
                o["pdf_page"],
                o["start"],
                o["end"],
                o["basis"],
                o["verification"],
            )
            for o in corpus.operations
        ),
    )


def active_dataset(connection: Connection) -> str:
    found = connection.execute(
        text("SELECT sha256 FROM corpus_datasets WHERE active")
    ).scalar_one_or_none()
    if not found:
        raise IndexUnavailable("No corpus is stored. Run scripts/legal_index.py import.")
    return found


def chunk_corpus(
    engine: Engine, corpus: RetrievalCorpus, config: ChunkConfig, count, tokenizer: str
) -> dict:
    """Cut each stored document that this configuration has not cut yet."""
    identity = fingerprint({"chunking": config.identity, "tokenizer": tokenizer})
    started, written, failures, documents = time.monotonic(), 0, [], 0
    with engine.begin() as connection:
        dataset = active_dataset(connection)
        connection.execute(
            text("INSERT INTO corpus_chunkings VALUES (:i,:c) ON CONFLICT DO NOTHING"),
            {"i": identity, "c": json.dumps({**asdict(config), "tokenizer": tokenizer})},
        )
        waiting = connection.execute(
            text("""
SELECT document_id, revision FROM corpus_dataset_documents d WHERE dataset=:d AND NOT EXISTS
 (SELECT 1 FROM corpus_chunks c WHERE c.chunking=:i AND c.revision=d.revision)
ORDER BY document_id"""),
            {"d": dataset, "i": identity},
        ).all()
    for document, revision in waiting:
        chunker = DocumentChunker(corpus, document, config, count)
        chunks = chunker.build()
        failures += chunker.failures
        with engine.begin() as connection:  # One transaction for each document: resumable.
            written += _write_chunks(connection, identity, revision, chunks)
        documents += 1
    return {
        "chunking": identity,
        "documents_chunked": documents,
        "chunks_written": written,
        "failures": failures,
        "seconds": round(time.monotonic() - started, 1),
    }


def _write_chunks(connection, identity, revision, chunks: list[Chunk]) -> int:
    return copy_rows(
        connection,
        "corpus_chunks",
        "chunking,revision,ordinal,provision_id,unit_id,member_ids,start_offset,end_offset,"
        "token_count,context_prefix,search_text,input_sha256",
        (
            (
                identity,
                revision,
                c.ordinal,
                c.provision_id,
                c.unit_id,
                list(c.member_ids),
                c.start,
                c.end,
                c.token_count,
                c.prefix,
                c.text,
                c.input_sha256,
            )
            for c in chunks
        ),
    )


def save_profile(connection: Connection, embedder) -> str:
    profile = fingerprint(embedder.profile)
    connection.execute(
        text("INSERT INTO corpus_embedding_profiles VALUES (:i,:m,:d,:c) ON CONFLICT DO NOTHING"),
        {
            "i": profile,
            "m": embedder.profile["model"],
            "d": embedder.dimensions,
            "c": json.dumps(embedder.profile),
        },
    )
    return profile


def embed_chunks(
    engine: Engine,
    embedder,
    chunking: str,
    *,
    batch: int = 16,
    save_every: int = 256,
    seconds: float | None = None,
    only: list[str] | None = None,
    say=print,
) -> dict:
    """Embed the texts that have no vector yet. Every saved group is a checkpoint."""
    started = time.monotonic()
    with engine.begin() as connection:
        dataset = active_dataset(connection)
        profile = save_profile(connection, embedder)
        waiting = connection.execute(
            text("""
SELECT input_sha256,
 min(context_prefix || E'\\n' || search_text) FILTER (WHERE context_prefix <> ''),
 min(search_text), max(token_count)
FROM corpus_chunks c JOIN corpus_dataset_documents d ON d.revision=c.revision AND d.dataset=:d
WHERE chunking=:c AND (CAST(:only AS text[]) IS NULL OR d.document_id = ANY(:only))
 AND NOT EXISTS
 (SELECT 1 FROM corpus_embeddings e WHERE e.profile=:p AND e.input_sha256=c.input_sha256)
GROUP BY input_sha256 ORDER BY max(token_count) DESC, input_sha256"""),
            {"d": dataset, "c": chunking, "p": profile, "only": only},
        ).all()
    done, tokens, failed = 0, 0, []
    for at in range(0, len(waiting), save_every):
        if seconds and time.monotonic() - started > seconds:
            break
        group = waiting[at : at + save_every]
        rows = []
        for n in range(0, len(group), batch):
            part = group[n : n + batch]
            try:
                vectors = embedder.passages([full or plain for _, full, plain, _ in part])
            except CorpusError as error:
                failed += [{"input": row[0], "error": str(error)} for row in part]
                continue
            rows += [
                (profile, row[0], "[" + ",".join(f"{x:.7g}" for x in vector) + "]")
                for row, vector in zip(part, vectors, strict=True)
            ]
            tokens += sum(row[3] for row in part)
        with engine.begin() as connection:
            copy_rows(connection, "corpus_embeddings", "profile,input_sha256,embedding", rows)
        done += len(rows)
        spent = time.monotonic() - started
        say(f"{done}/{len(waiting)} vectors, {done / spent:.1f} a second", flush=True)
    return {
        "profile": profile,
        "vectors_written": done,
        "vectors_waiting": len(waiting) - done,
        "failed": failed,
        "tokens": tokens,
        "seconds": round(time.monotonic() - started, 1),
    }


def index_name(profile: str) -> str:
    return f"corpus_hnsw_{profile[:16]}"


def build_hnsw(engine: Engine, profile: str, m: int = 16, ef_construction: int = 128) -> dict:
    """Approximate index over one profile. Exact search stays possible without it."""
    started = time.monotonic()
    with engine.begin() as connection:
        size = connection.execute(
            text("SELECT dimensions FROM corpus_embedding_profiles WHERE id=:p"), {"p": profile}
        ).scalar_one()
        connection.execute(text("SET LOCAL maintenance_work_mem='512MB'"))
        # Docker gives a container 64 MB of shared memory, which parallel workers would exceed.
        connection.execute(text("SET LOCAL max_parallel_maintenance_workers=0"))
        connection.execute(text(f"DROP INDEX IF EXISTS {index_name(profile)}"))
        connection.execute(
            text(
                f"CREATE INDEX {index_name(profile)} ON corpus_embeddings USING hnsw "
                f"((embedding::vector({int(size)})) vector_ip_ops) "
                f"WITH (m={int(m)}, ef_construction={int(ef_construction)}) "
                f"WHERE profile='{profile}'"
            )
        )
        bytes_ = connection.execute(
            text("SELECT pg_relation_size(CAST(:n AS regclass))"), {"n": index_name(profile)}
        ).scalar_one()
    return {"seconds": round(time.monotonic() - started, 1), "bytes": bytes_}


def check_index(connection: Connection, dataset: str, chunking: str, profile: str | None) -> dict:
    """Problems that must be zero before an index may be used."""
    keys = {"d": dataset, "c": chunking, "p": profile}
    queries = {
        "documents_without_chunks": """
SELECT count(*) FROM corpus_dataset_documents d WHERE dataset=:d AND EXISTS
 (SELECT 1 FROM corpus_provisions p WHERE p.revision=d.revision AND p.indexable)
 AND NOT EXISTS (SELECT 1 FROM corpus_chunks c WHERE c.revision=d.revision AND c.chunking=:c)""",
        "chunks_of_unreadable_text": """
SELECT count(*) FROM corpus_chunks c JOIN corpus_provisions p
 ON p.revision=c.revision AND p.id=c.unit_id
 JOIN corpus_dataset_documents d ON d.revision=c.revision AND d.dataset=:d
WHERE c.chunking=:c AND NOT p.indexable""",
        "chunks_outside_their_provision": """
SELECT count(*) FROM corpus_chunks c JOIN corpus_provisions p
 ON p.revision=c.revision AND p.id=c.provision_id
 JOIN corpus_dataset_documents d ON d.revision=c.revision AND d.dataset=:d
WHERE c.chunking=:c AND (c.start_offset < p.start_offset OR c.end_offset > p.end_offset)""",
        "provisions_not_in_any_chunk": """
SELECT count(*) FROM corpus_provisions p JOIN corpus_dataset_documents d
 ON d.revision=p.revision AND d.dataset=:d
WHERE p.indexable AND p.kind NOT IN ('SCHEDULE','ORDER') AND NOT EXISTS
 (SELECT 1 FROM corpus_chunks c WHERE c.chunking=:c AND c.revision=p.revision
  AND c.start_offset < p.end_offset AND c.end_offset > p.start_offset)""",
    }
    queries["provisions_not_on_their_page"] = """
SELECT count(*) FROM corpus_provisions p JOIN corpus_dataset_documents d
 ON d.revision=p.revision AND d.dataset=:d
 JOIN corpus_pages g ON g.revision=p.revision AND g.page=p.pdf_page
WHERE p.pdf_page=p.end_page
 AND strpos(g.raw_text, p.raw_text) > 0
 AND substr(g.raw_text, p.start_offset-g.start_offset+1, length(p.raw_text)) <> p.raw_text"""
    if profile:
        queries["chunks_without_a_vector"] = """
SELECT count(*) FROM corpus_chunks c JOIN corpus_dataset_documents d
 ON d.revision=c.revision AND d.dataset=:d
WHERE c.chunking=:c AND NOT EXISTS (SELECT 1 FROM corpus_embeddings e
 WHERE e.profile=:p AND e.input_sha256=c.input_sha256)"""
    return {
        name: connection.execute(
            text(query), {k: v for k, v in keys.items() if f":{k}" in query}
        ).scalar_one()
        for name, query in queries.items()
    }


def activate(engine: Engine, chunking: str, profile: str | None, summary: dict) -> dict:
    """Check the new index, then switch to it in one step. A failure leaves the old one in use."""
    with engine.begin() as connection:
        dataset = active_dataset(connection)
        run = connection.execute(
            text(
                "INSERT INTO corpus_index_runs(dataset,chunking,profile,status,summary) "
                "VALUES (:d,:c,:p,'BUILDING',:s) RETURNING id"
            ),
            {"d": dataset, "c": chunking, "p": profile, "s": json.dumps(summary)},
        ).scalar_one()
    with engine.begin() as connection:
        lock(connection)
        problems = check_index(connection, dataset, chunking, profile)
        if any(problems.values()):
            connection.execute(
                text(
                    "UPDATE corpus_index_runs SET status='FAILED',finished_at=now(),error=:e "
                    "WHERE id=:r"
                ),
                {"r": run, "e": json.dumps(problems)},
            )
        else:
            connection.execute(text("UPDATE corpus_index_runs SET active=false WHERE active"))
            connection.execute(
                text(
                    "UPDATE corpus_index_runs SET status='READY',active=true,finished_at=now() "
                    "WHERE id=:r"
                ),
                {"r": run},
            )
    return {"run": run, "active": not any(problems.values()), "problems": problems}


def active_run(connection: Connection) -> dict:
    row = (
        connection.execute(
            text("""
SELECT r.id, r.dataset, s.version, r.chunking, r.profile, k.config AS chunk_config,
 p.model, p.config AS profile_config, p.dimensions, r.finished_at
FROM corpus_index_runs r JOIN corpus_datasets s ON s.sha256=r.dataset
 JOIN corpus_chunkings k ON k.id=r.chunking
 LEFT JOIN corpus_embedding_profiles p ON p.id=r.profile WHERE r.active""")
        )
        .mappings()
        .one_or_none()
    )
    if row is None:
        raise IndexUnavailable("No search index is active. Run scripts/legal_index.py build.")
    return dict(row)


def statistics(connection: Connection, dataset: str, chunking: str, profile: str | None) -> dict:
    """Counts and sizes for the reports."""
    sizes = numpy.array(
        connection.execute(
            text(
                "SELECT token_count FROM corpus_chunks c JOIN corpus_dataset_documents d "
                "ON d.revision=c.revision AND d.dataset=:d WHERE chunking=:c"
            ),
            {"d": dataset, "c": chunking},
        )
        .scalars()
        .all()
    )
    row = connection.execute(
        text("""
SELECT count(*) AS provisions, count(*) FILTER (WHERE indexable) AS indexable,
 count(*) FILTER (WHERE candidate) AS candidate, count(*) FILTER (WHERE context) AS context,
 count(*) FILTER (WHERE quotable) AS quotable,
 count(*) FILTER (WHERE quotable AND NOT 'EDITOR_NOTE_INSIDE'=ANY(flags)) AS quotable_whole,
 count(*) FILTER (WHERE numerical) AS numerical,
 count(*) FILTER (WHERE user_evidence) AS user_evidence,
 count(*) FILTER (WHERE NOT indexable) AS excluded
FROM corpus_provisions p JOIN corpus_dataset_documents d
 ON d.revision=p.revision AND d.dataset=:d"""),
        {"d": dataset},
    ).mappings()
    chunks = connection.execute(
        text("""
SELECT count(*) AS chunks, count(DISTINCT input_sha256) AS distinct_inputs,
 count(DISTINCT (c.revision,unit_id)) AS units, count(*) FILTER (WHERE split.n > 1) AS child_chunks
FROM corpus_chunks c JOIN corpus_dataset_documents d ON d.revision=c.revision AND d.dataset=:d
 JOIN LATERAL (SELECT count(*) AS n FROM corpus_chunks x WHERE x.chunking=c.chunking
  AND x.revision=c.revision AND x.unit_id=c.unit_id) split ON true WHERE c.chunking=:c"""),
        {"d": dataset, "c": chunking},
    ).mappings()
    tables = connection.execute(
        text("""
SELECT relname, pg_total_relation_size(oid) FROM pg_class
WHERE relname LIKE 'corpus\\_%' AND relkind='r' ORDER BY 2 DESC""")
    ).all()
    result = {**row.one(), **chunks.one()}
    if len(sizes):
        result["tokens"] = {
            "mean": round(float(sizes.mean()), 1),
            **{f"p{q}": int(numpy.percentile(sizes, q)) for q in (10, 50, 90, 95, 99)},
            "max": int(sizes.max()),
        }
    result["table_bytes"] = dict(tables)
    if profile:
        result["hnsw_bytes"] = connection.execute(
            text("SELECT pg_relation_size(to_regclass(:n))"), {"n": index_name(profile)}
        ).scalar()
    result["database_bytes"] = connection.execute(
        text("SELECT pg_database_size(current_database())")
    ).scalar()
    return result


def prune(engine: Engine) -> dict:
    """Remove data that no kept run needs: inactive datasets, their revisions and loose vectors.

    Only rows that this module can rebuild from the files are removed. Benchmark results keep
    their dataset.
    """
    with engine.begin() as connection:
        lock(connection)
        kept = (
            "SELECT dataset FROM corpus_index_runs WHERE active UNION "
            "SELECT dataset FROM corpus_benchmark_runs"
        )
        counts = {}
        for name, query in {
            "runs": "DELETE FROM corpus_index_runs r WHERE NOT active AND NOT EXISTS "
            "(SELECT 1 FROM corpus_benchmark_runs b WHERE b.index_run=r.id)",
            "datasets": f"DELETE FROM corpus_datasets WHERE NOT active AND sha256 NOT IN ({kept})"
            " AND sha256 NOT IN (SELECT dataset FROM corpus_index_runs)",
            "documents": "DELETE FROM corpus_documents WHERE revision NOT IN "
            "(SELECT revision FROM corpus_dataset_documents)",
            "chunks": "DELETE FROM corpus_chunks WHERE chunking NOT IN "
            "(SELECT chunking FROM corpus_index_runs)",
            "chunkings": "DELETE FROM corpus_chunkings WHERE id NOT IN "
            "(SELECT chunking FROM corpus_index_runs)",
            "vectors": "DELETE FROM corpus_embeddings WHERE input_sha256 NOT IN "
            "(SELECT input_sha256 FROM corpus_chunks)",
        }.items():
            counts[name] = connection.execute(text(query)).rowcount
    return counts
