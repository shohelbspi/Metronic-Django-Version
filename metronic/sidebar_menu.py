"""Static equivalent of Laravel's Config/sidebar.php -- the nav tree rendered
by the {% sidebar %} template tag. Each non-header entry may declare a
`permission` codename (checked via `user.has_permission`, with the usual
superadmin bypass); omitting it means "visible to any authenticated user".

Other apps own their own menu entries in an app-level `sidebar_menu.py`
(e.g. course.sidebar_menu.COURSE_SIDEBAR_MENU) and are appended below, so
this file doesn't have to grow with every new app."""

from course.sidebar_menu import COURSE_SIDEBAR_MENU

SIDEBAR_MENU = [
    {'header': 'Navigation'},
    {
        'icon': 'bi bi-speedometer2',
        'title': 'Dashboard',
        'url': '/authorization/',
    },
    {'header': 'Authentication'},
    {
        'title': 'User',
        'icon': 'fas fa-user',
        'url': '/authorization/users/',
        'permission': 'user_index',
    },
    {
        'title': 'Role',
        'icon': 'fas fa-user-cog',
        'url': '/authorization/roles/',
        'superadmin_only': True,
    },
    {
        'header': 'Settings',
        'permission': 'authorization_setting_header',
    },
    {
        'title': 'General Setting',
        'icon': 'bi bi-gear',
        'url': '/settings/',
        'superadmin_only': True,
    },
    {
        'title': 'Module Blocking',
        'icon': 'bi bi-gear',
        'url': '/authorization/app-modules/',
        'superadmin_only': True,
    },
] + COURSE_SIDEBAR_MENU
