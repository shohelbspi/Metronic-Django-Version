
# example of other app siderbar use
# from course.sidebar_menu import COURSE_SIDEBAR_MENU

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
] 
# + COURSE_SIDEBAR_MENU
