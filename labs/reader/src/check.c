/* A tiny strict stream checker. Each token has three bytes. */
#include <stdio.h>
#include <string.h>

int main(void) {
    const char *expected[] = {"101", "102", "103"};
    unsigned seen[3] = {0};
    unsigned used = 0;
    unsigned char token[3];
    int invalid = 0;
    for (;;) {
        int ch = getchar();
        if (ch == EOF && ferror(stdin)) {
            perror("input");
            return 2;
        }
        if (ch != '\n' && ch != EOF) {
            if (used < 3) token[used++] = (unsigned char)ch;
            else used = 4;
            continue;
        }
        if (ch == EOF && used == 0) break;
        int id = 0;
        while (id < 3 && (used != 3 || memcmp(expected[id], token, 3))) ++id;
        if (id == 3) {
            fprintf(stderr, "invalid token\n");
            invalid = 1;
        } else if (seen[id]) {
            fprintf(stderr, "duplicate %s\n", expected[id]);
            invalid = 1;
        } else seen[id] = 1;
        if (ch == EOF) break;
        used = 0;
    }
    for (int i = 0; i < 3; i++) {
        if (!seen[i]) {
            fprintf(stderr, "missing %s\n", expected[i]);
            invalid = 1;
        }
    }
    if (invalid) return 1;
    if (puts("complete") == EOF || fflush(stdout)) return 2;
    return 0;
}
