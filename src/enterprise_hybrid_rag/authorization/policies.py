from __future__ import annotations

from enterprise_hybrid_rag.common.schemas import Chunk, Classification, UserIdentity

CLASSIFICATION_RANK: dict[Classification, int] = {
    "public": 0,
    "internal": 1,
    "confidential": 2,
    "restricted": 3,
}


def can_access_chunk(user: UserIdentity, chunk: Chunk) -> bool:
    if not chunk.is_active:
        return False
    if user.role == "enterprise_admin":
        return True
    if CLASSIFICATION_RANK[chunk.classification] > CLASSIFICATION_RANK[user.clearance]:
        return False
    if chunk.region not in {"global", user.region}:
        return False
    role_allowed = user.role in chunk.allowed_roles or "all_employees" in chunk.allowed_roles
    group_allowed = bool(set(user.groups).intersection(chunk.allowed_groups))
    return role_allowed and group_allowed


def filter_authorized_chunks(user: UserIdentity, chunks: list[Chunk]) -> list[Chunk]:
    return [chunk for chunk in chunks if can_access_chunk(user, chunk)]
