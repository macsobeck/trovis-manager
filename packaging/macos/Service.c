#include <Python.h>
#include <mach-o/dyld.h>
#include <stdio.h>
#include <stdlib.h>
#include <limits.h>
#include <string.h>

static void check(PyStatus status) {
    if (PyStatus_Exception(status)) Py_ExitStatusException(status);
}

static wchar_t *bundle_path(const char *base, const char *relative) {
    char joined[PATH_MAX];
    if (snprintf(joined, sizeof(joined), "%s/%s", base, relative) >= sizeof(joined)) exit(2);
    wchar_t *path = Py_DecodeLocale(joined, NULL);
    if (!path) exit(2);
    return path;
}

int main(int argc, char **argv) {
    char exe[PATH_MAX], actual[PATH_MAX];
    uint32_t size = sizeof(exe);
    if (_NSGetExecutablePath(exe, &size) || !realpath(exe, actual)) return 2;
    for (int i = 0; i < 2; i++) {
        char *slash = strrchr(actual, '/');
        if (!slash) return 2;
        *slash = 0;
    }
    PyConfig c;
    PyConfig_InitIsolatedConfig(&c);
    c.parse_argv = 0;
    c.site_import = 0;
    c.write_bytecode = 0;
    c.module_search_paths_set = 1;
    c.home = bundle_path(actual, "Resources");
    c.run_filename = bundle_path(actual, "Resources/app/app.py");
    check(PyConfig_SetBytesArgv(&c, argc, argv));
    const char *relative[] = {"Resources/app", "Frameworks", "Resources/python314.zip"};
    for (size_t i = 0; i < sizeof(relative) / sizeof(*relative); i++) {
        wchar_t *path = bundle_path(actual, relative[i]);
        check(PyWideStringList_Append(&c.module_search_paths, path));
        PyMem_RawFree(path);
    }
    check(Py_InitializeFromConfig(&c));
    PyConfig_Clear(&c);
    return Py_RunMain();
}
