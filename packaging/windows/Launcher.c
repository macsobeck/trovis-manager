/* Start the portable application through its existing Windows launcher. */

#include <windows.h>
#include <shellapi.h>
#include <wchar.h>

int WINAPI wWinMain(HINSTANCE instance, HINSTANCE previous, PWSTR arguments, int show)
{
    WCHAR path[32768];
    WCHAR directory[32768];
    DWORD length = GetModuleFileNameW(NULL, path, ARRAYSIZE(path));
    if (!length || length >= ARRAYSIZE(path))
        goto failed;

    WCHAR *name = wcsrchr(path, L'\\');
    if (!name || (size_t)(name - path) + ARRAYSIZE(L"\\Start.cmd") > ARRAYSIZE(path))
        goto failed;

    *name = L'\0';
    wcscpy(directory, path);
    wcscpy(name, L"\\Start.cmd");
    if (GetFileAttributesW(path) == INVALID_FILE_ATTRIBUTES)
        goto failed;

    HINSTANCE result = ShellExecuteW(NULL, L"open", path, NULL, directory, SW_SHOWNORMAL);
    if ((INT_PTR)result > 32)
        return 0;

failed:
    MessageBoxW(NULL, L"Start.cmd could not be opened. Extract the entire TROVIS MANAGER archive.",
                L"TROVIS MANAGER", MB_OK | MB_ICONERROR);
    return 1;
}
