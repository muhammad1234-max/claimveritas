"""Local embedding and reranking models. Inference never uses the network.

Weights come from the publisher's own repository at a pinned commit, and every file is checked
against a pinned SHA-256. Only ONNX graphs are loaded, so no remote model code ever runs.
"""

import hashlib
import json
import os
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Protocol

from ..legal_corpus.sources import CorpusError

ROOT = Path(__file__).resolve().parents[5]
CACHE = ROOT / ".cache" / "models"


class ModelUnavailable(CorpusError):
    """The model files are not on this computer, or an optional package is missing."""


@dataclass(frozen=True)
class ModelFile:
    remote: str
    local: str
    bytes: int
    sha256: str


@dataclass(frozen=True)
class ModelSpec:
    name: str
    repository: str
    revision: str
    license: str
    kind: str  # "embedding" or "reranker"
    files: tuple[ModelFile, ...]
    dimensions: int = 0
    max_tokens: int = 512
    pooling: str = "mean"
    query_prefix: str = ""
    passage_prefix: str = ""
    note: str = ""
    graph: str = "model.onnx"

    def folder(self, cache: Path = CACHE) -> Path:
        return cache / f"{self.name}-{self.revision[:12]}"


def _e5(name, revision, dimensions, graphs, tokenizer, graph="model.onnx", note=""):
    return ModelSpec(
        name=name,
        repository=f"intfloat/{name.removesuffix('-int8')}",
        revision=revision,
        license="MIT",
        kind="embedding",
        files=(*graphs, tokenizer),
        dimensions=dimensions,
        query_prefix="query: ",
        passage_prefix="passage: ",
        graph=graph,
        note=note,
    )


SMALL = "614241f622f53c4eeff9890bdc4f31cfecc418b3"
BASE = "d128750597153bb5987e10b1c3493a34e5a4502a"
INT8_NOTE = "Publisher's own 8-bit graph. Smaller, but made for newer processors."
SMALL_TOKENS = ModelFile(
    "onnx/tokenizer.json",
    "tokenizer.json",
    17082730,
    "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39",
)
BASE_TOKENS = ModelFile(
    "onnx/tokenizer.json",
    "tokenizer.json",
    17082660,
    "62c24cdc13d4c9952d63718d6c9fa4c287974249e16b7ade6d5a85e7bbb75626",
)
SPECS = {
    spec.name: spec
    for spec in (
        _e5(
            "multilingual-e5-small",
            SMALL,
            384,
            (
                ModelFile(
                    "onnx/model.onnx",
                    "model.onnx",
                    470268510,
                    "ca456c06b3a9505ddfd9131408916dd79290368331e7d76bb621f1cba6bc8665",
                ),
            ),
            SMALL_TOKENS,
        ),
        _e5(
            "multilingual-e5-small-int8",
            SMALL,
            384,
            (
                ModelFile(
                    "onnx/model_qint8_avx512_vnni.onnx",
                    "model.onnx",
                    118346824,
                    "dd476dd0c2514e9b9be83aeb3853fac0763e0bdf4a71645407587d77c48a2d88",
                ),
            ),
            SMALL_TOKENS,
            note=INT8_NOTE,
        ),
        _e5(
            "multilingual-e5-base",
            BASE,
            768,
            (
                ModelFile(
                    "onnx/model.onnx",
                    "model.onnx",
                    1110059084,
                    "84a4d426f7e87a6bf5bf195f0bae2c4a7d15f675b23ca96f42fab8326d7a77aa",
                ),
            ),
            BASE_TOKENS,
        ),
        _e5(
            "multilingual-e5-base-int8",
            BASE,
            768,
            (
                ModelFile(
                    "onnx/model_qint8_avx512_vnni.onnx",
                    "model.onnx",
                    278686411,
                    "2523551878658b305550d8759443822dbfda9ed9c8012ef2c354ba2c5b9de503",
                ),
            ),
            BASE_TOKENS,
            note=INT8_NOTE,
        ),
        ModelSpec(
            name="bge-m3",
            repository="BAAI/bge-m3",
            revision="5617a9f61b028005a4858fdac845db406aefb181",
            license="MIT",
            kind="embedding",
            files=(
                ModelFile(
                    "onnx/model.onnx",
                    "model.onnx",
                    724923,
                    "f84251230831afb359ab26d9fd37d5936d4d9bb5d1d5410e66442f630f24435b",
                ),
                ModelFile(
                    "onnx/model.onnx_data",
                    "model.onnx_data",
                    2266820608,
                    "1eebfb28493f67bba03ce0ef64bfdc7fc5a3bd9d7493f818bb1d78cd798416b4",
                ),
                ModelFile(
                    "onnx/tokenizer.json",
                    "tokenizer.json",
                    17082821,
                    "6710678b12670bc442b99edc952c4d996ae309a7020c1fa0096dd245c2faf790",
                ),
            ),
            dimensions=1024,
            max_tokens=8192,
            pooling="cls",
        ),
        ModelSpec(
            name="mmarco-minilm-l12",
            repository="cross-encoder/mmarco-mMiniLMv2-L12-H384-v1",
            revision="1427fd652930e4ba29e8149678df786c240d8825",
            license="Apache-2.0",
            kind="reranker",
            files=(
                ModelFile(
                    "onnx/model_quint8_avx2.onnx",
                    "model.onnx",
                    118620016,
                    "6c2513767fb63d008a4377bef7a7a3555433d9436342bb53e35a3a72ffc52d4b",
                ),
                ModelFile(
                    "tokenizer.json",
                    "tokenizer.json",
                    17082660,
                    "62c24cdc13d4c9952d63718d6c9fa4c287974249e16b7ade6d5a85e7bbb75626",
                ),
            ),
        ),
        ModelSpec(
            name="bge-reranker-v2-m3-int8",
            repository="onnx-community/bge-reranker-v2-m3-ONNX",
            revision="6f5ff65298512715a1e669753bc754d2bc8f367b",
            license="Apache-2.0 (original BAAI model)",
            kind="reranker",
            files=(
                ModelFile(
                    "onnx/model_int8.onnx",
                    "model.onnx",
                    570727094,
                    "912fc1215c2dbff6499700534bd8d31253af01573861abbfc43afd1fab6cce5d",
                ),
                ModelFile(
                    "tokenizer.json",
                    "tokenizer.json",
                    17082900,
                    "8bf8afbfd11306bd872018c53bfdf2e160a56f8edbcf49933324404791c148d3",
                ),
            ),
            note="Community conversion. BAAI publishes no ONNX file. Used for timing only.",
        ),
    )
}


DEFAULT_EMBEDDER = "multilingual-e5-small"
DEFAULT_RERANKER = "mmarco-minilm-l12"


def spec(name: str) -> ModelSpec:
    if name not in SPECS:
        raise ModelUnavailable(f"There is no model profile named {name}")
    return SPECS[name]


def is_prepared(item: ModelSpec, cache: Path = CACHE) -> bool:
    folder = item.folder(cache)
    return all(
        (folder / f.local).exists() and (folder / f.local).stat().st_size == f.bytes
        for f in item.files
    )


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while block := stream.read(1 << 20):
            digest.update(block)
    return digest.hexdigest()


def prepare(item: ModelSpec, cache: Path = CACHE, say=print) -> Path:
    """Download the pinned files, going on from a partial file. The only step that needs a network.

    Requests name no user and no project.
    """
    import httpx

    folder = item.folder(cache)
    folder.mkdir(parents=True, exist_ok=True)
    for file in item.files:
        target = folder / file.local
        if (
            target.exists()
            and target.stat().st_size == file.bytes
            and _sha256(target) == file.sha256
        ):
            say(f"{item.name}: {file.local} is ready")
            continue
        partial = target.with_name(target.name + ".part")
        address = f"https://huggingface.co/{item.repository}/resolve/{item.revision}/{file.remote}"
        for attempt in range(6):
            have = partial.stat().st_size if partial.exists() else 0
            if have >= file.bytes:
                break
            try:
                with httpx.stream(
                    "GET",
                    address,
                    headers={"Range": f"bytes={have}-"} if have else {},
                    follow_redirects=True,
                    timeout=60,
                ) as reply:
                    reply.raise_for_status()
                    mode = "ab" if have and reply.status_code == 206 else "wb"
                    with partial.open(mode) as stream:
                        for block in reply.iter_bytes(1 << 20):
                            stream.write(block)
            except httpx.HTTPError as error:
                say(f"{item.name}: {type(error).__name__}, trying again")
                time.sleep(2**attempt)
        if not partial.exists() or _sha256(partial) != file.sha256:
            partial.unlink(missing_ok=True)
            raise ModelUnavailable(f"{item.name}: {file.local} does not match its pinned SHA-256")
        partial.replace(target)
        say(f"{item.name}: {file.local} downloaded and checked")
    (folder / "model.json").write_text(json.dumps(asdict(item), indent=1), encoding="utf-8")
    return folder


class Embedder(Protocol):
    """What the index and the search need from any embedding model."""

    name: str
    dimensions: int

    @property
    def profile(self) -> dict: ...

    def count(self, texts: list[str]) -> list[int]: ...

    def queries(self, texts: list[str]): ...

    def passages(self, texts: list[str]): ...


def _tokenizer(item: ModelSpec, cache: Path):
    try:
        from tokenizers import Tokenizer
    except ImportError as error:
        raise ModelUnavailable("Install the 'retrieval' extra to use local models") from error
    path = item.folder(cache) / "tokenizer.json"
    if not path.exists():
        raise ModelUnavailable(f"Run scripts/legal_index.py prepare-model --model {item.name}")
    tokenizer = Tokenizer.from_file(str(path))
    tokenizer.padding = tokenizer.truncation = None  # Nothing is ever shortened unseen.
    return tokenizer.compile()


def _cut(ids: list[int], limit: int) -> list[int]:
    """Keep the closing special token when a text has to be shortened."""
    return ids if len(ids) <= limit else [*ids[: limit - 1], ids[-1]]


def _session(item: ModelSpec, cache: Path, threads: int, device: str):
    try:
        import onnxruntime
    except ImportError as error:
        raise ModelUnavailable("Install the 'retrieval' extra to use local models") from error
    if not is_prepared(item, cache):
        raise ModelUnavailable(f"Run scripts/legal_index.py prepare-model --model {item.name}")
    options = onnxruntime.SessionOptions()
    options.intra_op_num_threads = threads
    options.log_severity_level = 3
    wanted = ["CPUExecutionProvider"]
    if device == "cuda":
        if "CUDAExecutionProvider" not in onnxruntime.get_available_providers():
            raise ModelUnavailable("CUDA was asked for, but this onnxruntime has no CUDA provider")
        wanted.insert(0, "CUDAExecutionProvider")
    return onnxruntime.InferenceSession(
        str(item.folder(cache) / item.graph), options, providers=wanted
    )


@dataclass
class _Local:
    spec: ModelSpec
    cache: Path = CACHE
    threads: int = field(default_factory=lambda: max(1, (os.cpu_count() or 2) // 2))
    device: str = "cpu"
    _session: object = None
    _tokenizer: object = None

    @property
    def name(self) -> str:
        return self.spec.name

    @property
    def tokenizer(self):
        if self._tokenizer is None:
            self._tokenizer = _tokenizer(self.spec, self.cache)
        return self._tokenizer

    @property
    def session(self):
        if self._session is None:
            self._session = _session(self.spec, self.cache, self.threads, self.device)
        return self._session

    def _run(self, encoded):
        import numpy

        width = max(map(len, encoded))
        pad = self.tokenizer.token_to_id("<pad>") or 0
        ids = numpy.full((len(encoded), width), pad, dtype=numpy.int64)
        mask = numpy.zeros((len(encoded), width), dtype=numpy.int64)
        for row, item in enumerate(encoded):
            ids[row, : len(item)] = item
            mask[row, : len(item)] = 1
        feed = {"input_ids": ids, "attention_mask": mask, "token_type_ids": numpy.zeros_like(ids)}
        names = {node.name for node in self.session.get_inputs()}
        return self.session.run(None, {k: v for k, v in feed.items() if k in names})[0], mask


@dataclass
class LocalEmbedder(_Local):
    @property
    def dimensions(self) -> int:
        return self.spec.dimensions

    @property
    def profile(self) -> dict:
        """Everything that changes a vector. Its fingerprint keys the stored vectors."""
        return {
            "model": self.spec.repository,
            "revision": self.spec.revision,
            "weights_sha256": [f.sha256 for f in self.spec.files],
            "dimensions": self.spec.dimensions,
            "pooling": self.spec.pooling,
            "normalized": True,
            "query_prefix": self.spec.query_prefix,
            "passage_prefix": self.spec.passage_prefix,
        }

    def count(self, texts: list[str]) -> list[int]:
        """Tokens of a passage as the model sees it, with its prefix and special tokens."""
        prefix = self.spec.passage_prefix
        return [len(e.ids) for e in self.tokenizer.encode_batch([prefix + t for t in texts])]

    def queries(self, texts: list[str]):
        return self._embed([self.spec.query_prefix + t for t in texts], cut=True)

    def passages(self, texts: list[str]):
        return self._embed([self.spec.passage_prefix + t for t in texts], cut=False)

    def _embed(self, texts, cut):
        import numpy

        encoded = [e.ids for e in self.tokenizer.encode_batch(texts)]
        if not cut and max(map(len, encoded)) > self.spec.max_tokens:
            raise CorpusError("A passage is longer than the model limit. Chunk it first.")
        encoded = [_cut(ids, self.spec.max_tokens) for ids in encoded]
        hidden, mask = self._run(encoded)
        if self.spec.pooling == "cls":
            vectors = hidden[:, 0] if hidden.ndim == 3 else hidden
        else:
            weights = mask[:, :, None].astype(numpy.float32)
            vectors = (hidden * weights).sum(1) / weights.sum(1)
        return checked(vectors, self.spec.dimensions)


def checked(vectors, dimensions: int):
    """Unit-length vectors of the right size, or an error. A bad vector never reaches the index."""
    import numpy

    vectors = numpy.asarray(vectors, dtype=numpy.float32)
    if vectors.ndim != 2 or vectors.shape[1] != dimensions:
        raise CorpusError(f"Expected vectors of {dimensions} numbers, got {vectors.shape}")
    length = numpy.linalg.norm(vectors, axis=1, keepdims=True)
    if not numpy.isfinite(vectors).all() or (length < 1e-6).any():
        raise CorpusError("The model returned a vector that is empty or not a number")
    return vectors / length


@dataclass
class LocalReranker(_Local):
    max_pair_tokens: int = 320

    def scores(self, query: str, passages: list[str], batch: int = 8) -> list[float]:
        """Higher means closer in meaning. It is not a probability and not legal confidence."""
        pairs = self.tokenizer.encode_batch([(query, p) for p in passages])
        encoded = [_cut(e.ids, self.max_pair_tokens) for e in pairs]
        order = sorted(range(len(encoded)), key=lambda i: len(encoded[i]))
        result = [0.0] * len(encoded)
        for n in range(0, len(order), batch):
            rows = order[n : n + batch]
            logits, _ = self._run([encoded[i] for i in rows])
            for i, value in zip(rows, logits[:, 0], strict=True):
                result[i] = float(value)
        return result


def fingerprint(value: dict) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()


def spec_for(profile: dict) -> ModelSpec | None:
    """The known model that made vectors with this profile, or None."""
    for item in SPECS.values():
        if [f.sha256 for f in item.files] == profile.get("weights_sha256"):
            return item
    return None
