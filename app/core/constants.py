from enum import Enum


class Role(str, Enum):
    ADMIN = "Administrateur"
    AGENT = "Agent"
    READ_ONLY = "Lecture seule"


ROLE_HIERARCHY = {
    Role.ADMIN: 100,
    Role.AGENT: 50,
    Role.READ_ONLY: 10,
}


class Permission(str, Enum):
    # Marches
    MARCHE_CREATE = "marche:create"
    MARCHE_READ = "marche:read"
    MARCHE_UPDATE = "marche:update"
    MARCHE_DELETE = "marche:delete"

    # Ordres de service
    OS_CREATE = "os:create"
    OS_READ = "os:read"
    OS_UPDATE = "os:update"
    OS_DELETE = "os:delete"

    # Utilisateurs
    USER_CREATE = "user:create"
    USER_READ = "user:read"
    USER_UPDATE = "user:update"
    USER_DELETE = "user:delete"

    # Parametres
    SETTINGS_READ = "settings:read"
    SETTINGS_UPDATE = "settings:update"

    # Logs
    LOGS_READ = "logs:read"


ROLE_PERMISSIONS: dict[Role, list[Permission]] = {
    Role.ADMIN: [
        Permission.MARCHE_CREATE, Permission.MARCHE_READ,
        Permission.MARCHE_UPDATE, Permission.MARCHE_DELETE,
        Permission.OS_CREATE, Permission.OS_READ,
        Permission.OS_UPDATE, Permission.OS_DELETE,
        Permission.USER_CREATE, Permission.USER_READ,
        Permission.USER_UPDATE, Permission.USER_DELETE,
        Permission.SETTINGS_READ, Permission.SETTINGS_UPDATE,
        Permission.LOGS_READ,
    ],
    Role.AGENT: [
        Permission.MARCHE_CREATE, Permission.MARCHE_READ,
        Permission.MARCHE_UPDATE, Permission.MARCHE_DELETE,
        Permission.OS_CREATE, Permission.OS_READ,
        Permission.OS_UPDATE, Permission.OS_DELETE,
        Permission.SETTINGS_READ,
    ],
    Role.READ_ONLY: [
        Permission.MARCHE_READ,
        Permission.OS_READ,
        Permission.SETTINGS_READ,
    ],
}


def has_permission(role: Role, permission: Permission) -> bool:
    return permission in ROLE_PERMISSIONS.get(role, [])


def has_role_at_least(current: Role, minimum: Role) -> bool:
    return ROLE_HIERARCHY.get(current, 0) >= ROLE_HIERARCHY.get(minimum, 0)
