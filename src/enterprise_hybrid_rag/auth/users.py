from __future__ import annotations

from enterprise_hybrid_rag.common.schemas import UserIdentity

DEMO_USERS: dict[str, UserIdentity] = {
    "eng-employee": UserIdentity(
        user_id="eng-employee",
        display_name="Ava Engineer",
        role="engineering_employee",
        department="engineering",
        groups=["engineering", "shared"],
        region="india",
        clearance="internal",
    ),
    "finance-manager": UserIdentity(
        user_id="finance-manager",
        display_name="Dev Finance",
        role="finance_manager",
        department="finance",
        groups=["finance", "shared"],
        region="india",
        clearance="confidential",
    ),
    "hr-employee": UserIdentity(
        user_id="hr-employee",
        display_name="Mira HR",
        role="hr_employee",
        department="hr",
        groups=["hr", "shared"],
        region="india",
        clearance="internal",
    ),
    "security-auditor": UserIdentity(
        user_id="security-auditor",
        display_name="Noah Auditor",
        role="security_auditor",
        department="security",
        groups=["security", "shared"],
        region="india",
        clearance="restricted",
    ),
    "enterprise-admin": UserIdentity(
        user_id="enterprise-admin",
        display_name="Priya Admin",
        role="enterprise_admin",
        department="platform",
        groups=["engineering", "finance", "hr", "security", "shared", "executive"],
        region="india",
        clearance="restricted",
    ),
}


def get_user(user_id: str | None) -> UserIdentity:
    if not user_id:
        return DEMO_USERS["eng-employee"]
    if user_id not in DEMO_USERS:
        raise KeyError(f"Unknown demo user: {user_id}")
    return DEMO_USERS[user_id]


def list_users() -> list[UserIdentity]:
    return list(DEMO_USERS.values())
