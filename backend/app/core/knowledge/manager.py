"""
知识库管理器：文档分块、索引、向量检索。

检索方案：自实现 TF-IDF + 余弦相似度（字符级 bigram 分词），
完全不依赖 onnxruntime/torch/jieba，纯 Python 标准库实现。
适配中文：用字符级 2-gram 覆盖中文无空格分词的问题。
"""
import os
import re
import json
import math
import hashlib
from pathlib import Path
from typing import List, Dict, Optional

from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

# 文档分块参数
CHUNK_SIZE = 500        # 每块约 500 字符
CHUNK_OVERLAP = 80      # 块间重叠 80 字符
SUPPORTED_EXTENSIONS = {".md", ".txt", ".markdown"}

# 索引文件名（存于 CHROMA_PERSIST_PATH 目录下，实际是 JSON）
INDEX_FILE = "tfidf_index.json"


def _tokenize(text: str) -> List[str]:
    """
    分词：中文用字符级 bigram，英文用单词，统一小写。

    这种方式不依赖 jieba，对中文检索效果良好：
    "小红书运营" -> ["小红", "红书", "书运", "运营", "小红书", "运营"]
    """
    text = text.lower().strip()
    tokens = []

    # 提取英文单词（连续字母数字）
    for m in re.finditer(r"[a-z0-9]+", text):
        word = m.group()
        if len(word) >= 2:
            tokens.append(word)

    # 提取中文字符序列，做 bigram
    for m in re.finditer(r"[\u4e00-\u9fff]+", text):
        seg = m.group()
        if len(seg) >= 2:
            for i in range(len(seg) - 1):
                tokens.append(seg[i:i + 2])
        # 单字也保留（短查询时有用）
        if len(seg) == 1:
            tokens.append(seg)

    return tokens


class KnowledgeManager:
    """知识库管理器：文档索引与 TF-IDF 检索"""

    def __init__(self):
        self._index: Optional[Dict] = None  # 懒加载

    # ------------------------------------------------------------------
    # 存储路径
    # ------------------------------------------------------------------

    def _get_vault_path(self) -> Path:
        return Path(settings.resolve_path(settings.OBSIDIAN_VAULT_PATH)).resolve()

    def _get_index_path(self) -> Path:
        persist_dir = Path(settings.resolve_path(settings.CHROMA_PERSIST_PATH))
        persist_dir.mkdir(parents=True, exist_ok=True)
        return persist_dir / INDEX_FILE

    # ------------------------------------------------------------------
    # 索引加载/保存
    # ------------------------------------------------------------------

    def _load_index(self) -> Dict:
        """从磁盘加载索引（懒加载，单例）"""
        if self._index is not None:
            return self._index

        index_path = self._get_index_path()
        if index_path.exists():
            try:
                self._index = json.loads(index_path.read_text(encoding="utf-8"))
                logger.info(f"加载知识库索引: {len(self._index.get('chunks', []))} 块")
                return self._index
            except Exception as e:
                logger.error(f"加载索引失败: {e}")

        # 空索引
        self._index = {"chunks": [], "df": {}, "doc_count": 0}
        return self._index

    def _save_index(self):
        """保存索引到磁盘"""
        index_path = self._get_index_path()
        try:
            index_path.write_text(
                json.dumps(self._index, ensure_ascii=False),
                encoding="utf-8",
            )
        except Exception as e:
            logger.error(f"保存索引失败: {e}")

    # ------------------------------------------------------------------
    # 文档分块
    # ------------------------------------------------------------------

    def _split_text(self, text: str, source: str) -> List[Dict]:
        """按段落 + 长度分块"""
        chunks = []
        paragraphs = re.split(r"\n\s*\n", text)
        chunk_index = 0

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue

            if len(para) <= CHUNK_SIZE:
                chunks.append({
                    "id": self._doc_id(source, chunk_index),
                    "text": para,
                    "source": source,
                    "chunk_index": chunk_index,
                })
                chunk_index += 1
            else:
                start = 0
                while start < len(para):
                    end = start + CHUNK_SIZE
                    piece = para[start:end].strip()
                    if piece:
                        chunks.append({
                            "id": self._doc_id(source, chunk_index),
                            "text": piece,
                            "source": source,
                            "chunk_index": chunk_index,
                        })
                        chunk_index += 1
                    if end >= len(para):
                        break
                    start = end - CHUNK_OVERLAP

        return chunks

    def _doc_id(self, source: str, chunk_index: int) -> str:
        raw = f"{source}:{chunk_index}"
        return hashlib.md5(raw.encode("utf-8")).hexdigest()

    # ------------------------------------------------------------------
    # TF-IDF 计算
    # ------------------------------------------------------------------

    def _compute_tf(self, tokens: List[str]) -> Dict[str, float]:
        """词频 (TF)：归一化"""
        tf = {}
        total = len(tokens)
        if total == 0:
            return tf
        for t in tokens:
            tf[t] = tf.get(t, 0) + 1
        for t in tf:
            tf[t] = tf[t] / total
        return tf

    def _compute_idf(self, term: str) -> float:
        """逆文档频率 (IDF)"""
        df = self._index["df"].get(term, 0)
        n = self._index["doc_count"]
        if df == 0 or n == 0:
            return 0.0
        return math.log((n + 1) / (df + 1)) + 1

    def _vectorize(self, tokens: List[str]) -> Dict[str, float]:
        """TF-IDF 向量化"""
        tf = self._compute_tf(tokens)
        vec = {}
        for term, tf_val in tf.items():
            vec[term] = tf_val * self._compute_idf(term)
        return vec

    @staticmethod
    def _cosine_similarity(v1: Dict[str, float], v2: Dict[str, float]) -> float:
        """余弦相似度"""
        if not v1 or not v2:
            return 0.0
        # 点积
        dot = sum(v1.get(t, 0) * v2.get(t, 0) for t in v1 if t in v2)
        # 模长
        norm1 = math.sqrt(sum(v * v for v in v1.values()))
        norm2 = math.sqrt(sum(v * v for v in v2.values()))
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot / (norm1 * norm2)

    # ------------------------------------------------------------------
    # 索引 / 同步
    # ------------------------------------------------------------------

    def index_file(self, file_path: Path) -> int:
        """索引单个文件，返回新增块数"""
        vault = self._get_vault_path()
        rel_path = str(file_path.relative_to(vault)).replace("\\", "/")

        try:
            content = file_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            logger.warning(f"跳过非 UTF-8 文件: {rel_path}")
            return 0
        except Exception as e:
            logger.error(f"读取文件失败 {rel_path}: {e}")
            return 0

        chunks = self._split_text(content, rel_path)
        if not chunks:
            return 0

        # 为每个块计算 token 和 TF 向量
        for chunk in chunks:
            tokens = _tokenize(chunk["text"])
            chunk["tf"] = self._compute_tf(tokens)
            # 统计 DF
            for term in set(tokens):
                self._index["df"][term] = self._index["df"].get(term, 0) + 1

        # 替换该文件已有的块（增量更新：先删旧的）
        self._index["chunks"] = [
            c for c in self._index["chunks"] if c["source"] != rel_path
        ] + chunks

        logger.info(f"已索引 {rel_path}: {len(chunks)} 块")
        return len(chunks)

    def sync(self) -> Dict:
        """
        全量同步 vault：扫描所有支持的文件，重建索引。

        Returns:
            {"indexed": int, "files": int, "errors": int}
        """
        self._load_index()
        # 全量重建：清空现有索引
        self._index = {"chunks": [], "df": {}, "doc_count": 0}

        vault = self._get_vault_path()
        if not vault.exists():
            logger.warning(f"Vault 路径不存在: {vault}")
            return {"indexed": 0, "files": 0, "errors": 0, "message": "Vault 路径不存在"}

        total_chunks = 0
        file_count = 0
        errors = 0

        for root, dirs, files in os.walk(vault):
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            for fname in files:
                ext = Path(fname).suffix.lower()
                if ext not in SUPPORTED_EXTENSIONS:
                    continue
                fpath = Path(root) / fname
                try:
                    total_chunks += self.index_file(fpath)
                    file_count += 1
                except Exception as e:
                    logger.error(f"索引失败 {fname}: {e}")
                    errors += 1

        self._index["doc_count"] = file_count
        self._save_index()

        result = {"indexed": total_chunks, "files": file_count, "errors": errors}
        logger.info(f"同步完成: {result}")
        return result

    # ------------------------------------------------------------------
    # 检索
    # ------------------------------------------------------------------

    def search(self, query: str, limit: int = 5) -> List[Dict]:
        """
        TF-IDF 向量检索：返回与 query 最相关的文档块。

        Args:
            query: 查询文本
            limit: 返回数量

        Returns:
            [{"content": str, "source": str, "score": float}, ...]
        """
        if not query.strip():
            return []

        self._load_index()
        chunks = self._index.get("chunks", [])
        if not chunks:
            return []

        # 向量化查询
        query_tokens = _tokenize(query)
        query_vec = self._vectorize(query_tokens)

        # 重新计算每个 chunk 的 TF-IDF 向量（因为 IDF 可能变了）
        scored = []
        for chunk in chunks:
            chunk_vec = {}
            tf = chunk.get("tf", {})
            for term, tf_val in tf.items():
                chunk_vec[term] = tf_val * self._compute_idf(term)

            score = self._cosine_similarity(query_vec, chunk_vec)
            if score > 0:
                scored.append({
                    "content": chunk["text"],
                    "source": chunk["source"],
                    "score": round(score, 4),
                })

        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:limit]

    def build_context(self, query: str, limit: int = 3) -> str:
        """
        检索并拼装成可注入 LLM prompt 的上下文文本。
        无结果返回空字符串。
        """
        results = self.search(query, limit=limit)
        if not results:
            return ""

        parts = []
        for i, item in enumerate(results, 1):
            parts.append(
                f"【参考资料{i}】(来源: {item['source']}，相关度: {item['score']})\n{item['content']}"
            )
        return "\n\n".join(parts)

    def get_stats(self) -> Dict:
        """获取知识库统计信息"""
        self._load_index()
        return {
            "total_chunks": len(self._index.get("chunks", [])),
            "total_files": self._index.get("doc_count", 0),
            "vocabulary": len(self._index.get("df", {})),
        }


# 全局单例
knowledge_manager = KnowledgeManager()
