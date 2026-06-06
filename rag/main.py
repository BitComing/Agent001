"""
RAG 文档向量化模块
------------------
从 docdb 加载 Markdown 文档 → 语义分块 → Embedding → 存入 ChromaDB 向量数据库
"""

import os
import re
import sys
from pathlib import Path

from dotenv import load_dotenv

import chromadb

# Windows GBK 编码环境下 stdout 支持 emoji
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DOCDB_PATH = BASE_DIR / "docdb"
CHROMA_PATH = BASE_DIR / "chroma_db"

CHUNK_SIZE = 500
CHUNK_OVERLAP = 100
BATCH_SIZE = 32

EMBEDDING_MODEL = "BAAI/bge-small-zh-v1.5"

# ============================================================
# 1. 文档加载
# ============================================================

def load_documents(docdb_path: str | Path = DOCDB_PATH) -> list[dict]:
    """遍历 docdb 目录，读取所有 .md 文件"""
    docs = []
    for root, _dirs, files in os.walk(docdb_path):
        for f in files:
            if not f.endswith(".md"):
                continue
            filepath = os.path.join(root, f)
            with open(filepath, "r", encoding="utf-8") as fp:
                content = fp.read()
            rel_path = os.path.relpath(filepath, docdb_path)
            # 第一级目录名作为分类（如 "01 agent面试题"）
            category = rel_path.split(os.sep)[0]
            docs.append({
                "path": filepath,
                "filename": f,
                "category": category,
                "content": content,
            })
    return docs


# ============================================================
# 2. 文档分块 (Chunking)
# ============================================================

def split_by_markdown_headers(text: str) -> list[str]:
    """
    Markdown 感知的分块策略：
    1. 先按 ## 标题切分（保证大节完整）
    2. 过长的节按 ### 标题再切
    3. 仍然过长的按段落切，带 overlap
    """
    # Step 1 — 按 ## 标题切
    sections = re.split(r"\n(?=## )", text)
    chunks: list[str] = []

    for section in sections:
        section = section.strip()
        if not section:
            continue
        if len(section) <= CHUNK_SIZE:
            chunks.append(section)
            continue

        # Step 2 — 按 ### 标题进一步切
        subs = re.split(r"\n(?=### )", section)
        for sub in subs:
            sub = sub.strip()
            if not sub:
                continue
            if len(sub) <= CHUNK_SIZE:
                chunks.append(sub)
            else:
                # Step 3 — 按段落切，带重叠
                sub_chunks = _split_by_paragraphs(sub)
                chunks.extend(sub_chunks)

    return [c for c in chunks if c and len(c) > 10]


def _split_by_paragraphs(text: str) -> list[str]:
    """按段落递归切分，保留 chunk 间重叠避免语义断裂"""
    paragraphs = text.split("\n\n")
    chunks: list[str] = []
    current = ""

    for para in paragraphs:
        para = para.strip()
        if not para:
            continue

        if len(current) + len(para) + 2 <= CHUNK_SIZE:
            current = current + "\n\n" + para if current else para
        else:
            if current:
                chunks.append(current)

            # 单段落仍超长 → 按句子切
            if len(para) > CHUNK_SIZE:
                _split_long_paragraph(para, chunks)
                current = ""
            else:
                # 新 chunk 开头携带上一段末尾作为 overlap
                if current and CHUNK_OVERLAP > 0:
                    overlap_text = current[-CHUNK_OVERLAP:].lstrip()
                    current = overlap_text + "\n\n" + para if overlap_text else para
                else:
                    current = para

    if current.strip():
        chunks.append(current.strip())

    return chunks


def _split_long_paragraph(para: str, out: list[str]):
    """超长段落按句子边界切分"""
    sentences = re.split(r"(?<=[。！？.!?])\s*", para)
    buf = ""
    for sent in sentences:
        sent = sent.strip()
        if not sent:
            continue
        if len(buf) + len(sent) <= CHUNK_SIZE:
            buf += sent
        else:
            if buf:
                out.append(buf.strip())
            buf = sent
    if buf.strip():
        out.append(buf.strip())


def chunk_documents(docs: list[dict]) -> list[dict]:
    """对所有文档分块，返回带元数据的 chunk 列表"""
    all_chunks: list[dict] = []
    for doc in docs:
        chunks = split_by_markdown_headers(doc["content"])
        for i, chunk_text in enumerate(chunks):
            all_chunks.append({
                "filename": doc["filename"],
                "path": doc["path"],
                "category": doc["category"],
                "chunk_index": i,
                "content": chunk_text,
            })
    return all_chunks


# ============================================================
# 3. 向量数据库 (ChromaDB)
# ============================================================

class VectorStore:
    """ChromaDB 封装：embedding 生成 + 存储 + 检索"""

    def __init__(self, persist_path: str | Path = CHROMA_PATH, collection_name: str = "agent_knowledge"):
        self.client = chromadb.PersistentClient(path=str(persist_path))
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )

        from sentence_transformers import SentenceTransformer
        self.embedder = SentenceTransformer(EMBEDDING_MODEL)

    def _embed(self, texts: list[str]) -> list[list[float]]:
        """批量生成 embedding 向量"""
        embeddings = self.embedder.encode(
            texts,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        return embeddings.tolist()

    def add(self, chunks: list[dict]):
        """批量添加文档块到向量库"""
        total = len(chunks)
        for i in range(0, total, BATCH_SIZE):
            batch = chunks[i : i + BATCH_SIZE]
            texts = [c["content"] for c in batch]
            ids = [
                _safe_id(f"{c['filename']}_chunk{c['chunk_index']}")
                for c in batch
            ]
            embeddings = self._embed(texts)
            metadatas = [
                {
                    "filename": c["filename"],
                    "path": c["path"],
                    "category": c["category"],
                    "chunk_index": c["chunk_index"],
                }
                for c in batch
            ]

            self.collection.add(
                ids=ids,
                embeddings=embeddings,
                documents=texts,
                metadatas=metadatas,
            )
            print(f"  ▸ 入库 {min(i + BATCH_SIZE, total)}/{total}")

    def search(self, query: str, top_k: int = 5) -> list[dict]:
        """语义检索，返回 top_k 个最相关文档块"""
        q_emb = self._embed([query])[0]
        results = self.collection.query(
            query_embeddings=[q_emb],
            n_results=top_k,
        )
        out = []
        ids_list = results.get("ids", [[]])[0]
        docs_list = results.get("documents", [[]])[0]
        metas_list = results.get("metadatas", [[]])[0]
        dists_list = results.get("distances", [[]])[0]

        for i in range(len(ids_list)):
            out.append({
                "id": ids_list[i],
                "content": docs_list[i],
                "metadata": metas_list[i],
                "distance": dists_list[i],
            })
        return out

    def count(self) -> int:
        return self.collection.count()

    def rebuild(self):
        """清空并重建 collection"""
        try:
            self.client.delete_collection("agent_knowledge")
        except Exception:
            pass
        self.collection = self.client.get_or_create_collection(
            name="agent_knowledge",
            metadata={"hnsw:space": "cosine"},
        )


def _safe_id(raw: str) -> str:
    """ChromaDB id 只允许字母数字下划线短横"""
    return re.sub(r"[^a-zA-Z0-9_\-]", "_", raw)


# ============================================================
# 4. 主流程
# ============================================================

def build_index(force_rebuild: bool = False):
    """完整构建向量索引：加载 → 分块 → 向量化 → 入库"""
    print("📄 1/4 加载文档...")
    docs = load_documents(DOCDB_PATH)
    print(f"     共 {len(docs)} 个文档")

    print("✂️  2/4 文档分块...")
    chunks = chunk_documents(docs)
    print(f"     共 {len(chunks)} 个块")

    print("🔢 3/4 初始化向量数据库 & Embedding 模型...")
    store = VectorStore(CHROMA_PATH)
    if force_rebuild:
        store.rebuild()
        print("     已清空旧索引")

    print("💾 4/4 向量化并入库...")
    store.add(chunks)
    print(f"✅  完成！向量库共 {store.count()} 条记录")
    return store


# 模块级单例：避免每次检索都重新加载模型权重
_store: VectorStore | None = None


def _get_store() -> VectorStore:
    global _store
    if _store is None:
        _store = VectorStore(CHROMA_PATH)
    return _store


def search(query: str, top_k: int = 5) -> list[dict]:
    """快捷检索接口（复用模型实例，避免重复加载权重）"""
    return _get_store().search(query, top_k)


# ============================================================
# CLI 入口
# ============================================================

def main():
    print("=" * 55)
    print("  RAG 文档向量化")
    print("=" * 55)

    # 构建索引
    # store = build_index(force_rebuild=True)

    # 检索
    # 简单检索测试
    print("\n" + "=" * 55)
    print("🔍 测试检索")
    print("=" * 55)
    test_queries = [
        "什么是 Agent？"
    ]
    for q in test_queries:
        print(f"\n❓ {q}")
        results = search(q, top_k=3)
        for j, r in enumerate(results):
            print(f"  {j+1}. [{r['metadata']['filename']}] "
                  f"dist={r['distance']:.4f}")
            print(f"     {r['content'][:120]}...")

if __name__ == "__main__":
    print("hello world")
    main()
