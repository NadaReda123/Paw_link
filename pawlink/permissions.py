"""PawLink - role based permissions (RBAC).
Roles:  visitor (not logged in)  <  user  <  admin
"""
VISITOR = {"view_clinics", "search_clinics", "view_listings"}
USER = VISITOR | {"add_listing", "delete_own_listing", "favorite", "edit_profile"}
ADMIN = USER | {"manage_clinics",      # add / edit / delete clinics
                "manage_services",     # add / delete services
                "manage_locations",    # add / rename / delete locations (areas) used by clinics & pets
                "moderate_listings"}   # delete ANY adoption listing

PERMISSIONS = {"visitor": VISITOR, "user": USER, "admin": ADMIN}


def role_of(user):
    return user["role"] if user else "visitor"


def can(user, permission):
    return permission in PERMISSIONS.get(role_of(user), VISITOR)


def require(user, permission):
    if not can(user, permission):
        raise PermissionError(f"Permission denied: '{permission}' requires a higher role "
                              f"(current role: {role_of(user)})")
