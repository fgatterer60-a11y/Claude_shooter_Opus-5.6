/* SPERRFEUER: startet den Spielkern (Blender) neben sich in derselben App,
   damit macOS nur eine App sieht: Name, Symbol und Fokus gehoeren SPERRFEUER.
   Einstellungen liegen in ~/Library/Application Support/SPERRFEUER */
#include <mach-o/dyld.h>
#include <libgen.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

int main(int n, char **a) {
    char roh[PATH_MAX], voll[PATH_MAX], r[PATH_MAX];
    char b[PATH_MAX + 80], f[PATH_MAX + 80], p[PATH_MAX + 80], u[PATH_MAX];
    uint32_t g = sizeof roh;
    int sim = 0, i, k = 0;
    if (_NSGetExecutablePath(roh, &g) || !realpath(roh, voll)) return 1;
    snprintf(r, sizeof r, "%s/../Resources", dirname(voll));
    snprintf(b, sizeof b, "%s/../MacOS/SPERRFEUER-Spiel", r);
    snprintf(f, sizeof f, "%s/spiel.blend", r);
    snprintf(p, sizeof p, "%s/spiel/spiel.py", r);
    const char *h = getenv("HOME");
    if (h) {
        snprintf(u, sizeof u, "%s/Library/Application Support/SPERRFEUER", h);
        mkdir(u, 0755);
        setenv("BLENDER_USER_RESOURCES", u, 1);
    }
    char **v = calloc(n + 10, sizeof *v);
    if (!v) return 1;
    for (i = 1; i < n; i++) if (!strcmp(a[i], "--test")) sim = 1; /* nur fuer die eigenen Pruefungen */
    v[k++] = b;
    v[k++] = "--factory-startup";
    if (sim) v[k++] = "--enable-event-simulate";
    v[k++] = f;
    v[k++] = "--python";
    v[k++] = p;
    v[k++] = "--";
    for (i = 1; i < n; i++) if (strncmp(a[i], "-psn", 4)) v[k++] = a[i];
    execv(b, v);
    perror("SPERRFEUER");
    return 1;
}
